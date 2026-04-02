from openai import OpenAI
from .config.settings import get_settings
from .prompts import TEXT_TO_SQL_SYSTEM_PROMPT
from .tools.core_functions import list_tables_tool, get_schema_tool, execute_sql_tool
from loguru import logger
import json
import os
import pandas as pd  # <--- 新增导入
from sqlalchemy import create_engine, text



class TextToSQLAgent:
    def __init__(self):
        self.settings = get_settings()
        self.client = OpenAI(
            api_key=self.settings.deepseek_api_key,
            base_url=self.settings.deepseek_base_url
        )
        self.model = "deepseek-chat"
        self.base_system_prompt = TEXT_TO_SQL_SYSTEM_PROMPT
        self.messages = []

        # Tools definition
        self.tools = [
            {
                "type": "function",
                "function": {
                    "name": "list_tables_tool",
                    "description": "List table names. Use filter_query to find relevant tables via RAG.",
                    "parameters": {
                        "type": "object",
                        "properties": {
                            "filter_query": {"type": "string", "description": "Keywords to filter tables."}
                        },
                        "required": ["filter_query"]
                    }
                }
            },
            {
                "type": "function",
                "function": {
                    "name": "get_schema_tool",
                    "description": "Get detailed schema (DDL + comments) for specific tables.",
                    "parameters": {
                        "type": "object",
                        "properties": {
                            "table_names": {
                                "type": "array",
                                "items": {"type": "string"},
                                "description": "List of table names."
                            }
                        },
                        "required": ["table_names"]
                    }
                }
            },
            {
                "type": "function",
                "function": {
                    "name": "execute_sql_tool",
                    "description": "Execute a SELECT SQL query.",
                    "parameters": {
                        "type": "object",
                        "properties": {
                            "sql_query": {"type": "string", "description": "The SELECT SQL query."}
                        },
                        "required": ["sql_query"]
                    }
                }
            }
        ]

        self.tool_map = {
            "list_tables_tool": list_tables_tool,
            "get_schema_tool": get_schema_tool,
            "execute_sql_tool": execute_sql_tool
        }

        self._load_few_shot_examples()

    def _load_few_shot_examples(self):
        try:
            current_dir = os.path.dirname(os.path.abspath(__file__))
            data_path = os.path.join(current_dir, "../data/few_shot_examples.json")
            if os.path.exists(data_path):
                with open(data_path, "r", encoding="utf-8") as f:
                    self.few_shot_examples = json.load(f)
            else:
                self.few_shot_examples = []
        except Exception as e:
            logger.warning(f"无法加载 Few-shot 示例: {e}")
            self.few_shot_examples = []

    def _construct_system_prompt(self, user_query: str) -> str:
        prompt = self.base_system_prompt
        if hasattr(self, 'few_shot_examples') and self.few_shot_examples:
            examples_text = "\n\n参考示例 (Few-shot Examples):\n"
            for ex in self.few_shot_examples[:2]:
                examples_text += f"Q: {ex['question']}\nSQL: {ex['sql']}\nThought: {ex['thought']}\n\n"
            prompt += examples_text
        return prompt

    def run(self, user_query: str):
        """
        运行 Agent 主循环。
        返回: dict { "text": str, "sql": str|None, "df": DataFrame|None }
        """
        current_system_prompt = self._construct_system_prompt(user_query)

        self.messages = []
        self.messages.append({"role": "system", "content": current_system_prompt})
        self.messages.append({"role": "user", "content": user_query})
        logger.info(f"User Query: {user_query}")

        # --- 新增：用于存储最后一次成功执行的 SQL 和数据 ---
        last_executed_sql = None
        last_execution_df = None

        max_turns = 10
        turn_count = 0

        while turn_count < max_turns:
            turn_count += 1

            try:
                response = self.client.chat.completions.create(
                    model=self.model,
                    messages=self.messages,
                    tools=self.tools,
                    tool_choice="auto"
                )

                message = response.choices[0].message
                self.messages.append(message)

                if message.tool_calls:
                    for tool_call in message.tool_calls:
                        function_name = tool_call.function.name
                        arguments = json.loads(tool_call.function.arguments)

                        logger.info(f"Agent executing tool: {function_name}")

                        result_str = ""

                        if function_name in self.tool_map:
                            func = self.tool_map[function_name]
                            try:
                                # 执行工具
                                raw_result = func(**arguments)

                                # --- 核心逻辑：如果是执行 SQL，额外保存 DataFrame ---
                                if function_name == "execute_sql_tool":
                                    sql_query = arguments.get("sql_query")
                                    last_executed_sql = sql_query  # 保存 SQL

                                    # 🚀 关键修改：不管工具返回什么，只要拿到 SQL，就强制重查一次获取 DataFrame
                                    # 这样可以避开工具返回值格式不一致的问题
                                    if sql_query:
                                        try:
                                            # 确保使用绝对路径
                                            engine = create_engine(self.settings.database_url)
                                            with engine.connect() as conn:
                                                last_execution_df = pd.read_sql_query(text(sql_query), conn)

                                            if not last_execution_df.empty:
                                                logger.info(
                                                    f"✅ 成功通过重查获取 DataFrame: {len(last_execution_df)} 行, {len(last_execution_df.columns)} 列")
                                            else:
                                                logger.warning("⚠️ SQL 执行成功，但结果为空表 (0 rows)")
                                                # 即使是空表，也保留 DataFrame 对象，不要设为 None，这样前端知道查过了

                                        except Exception as db_err:
                                            logger.error(f"❌ 重查 SQL 获取 DataFrame 失败: {db_err}")
                                            logger.error(f"   SQL: {sql_query}")
                                            last_execution_df = None
                                    else:
                                        logger.warning("⚠️ execute_sql_tool 被调用但未提取到 sql_query 参数")
                                        last_execution_df = None

                                    # raw_result 保持原样传给 LLM (无论是字符串还是列表)
                                    result_str = str(raw_result)
                                else:
                                    result_str = str(raw_result)

                            except Exception as e:
                                result_str = f"Error executing tool: {e}"
                                logger.error(result_str)

                            # 将结果回传给 LLM
                            self.messages.append({
                                "role": "tool",
                                "tool_call_id": tool_call.id,
                                "name": function_name,
                                "content": result_str
                            })
                        else:
                            logger.error(f"Unknown tool: {function_name}")

                    continue  # 继续循环让 LLM 处理工具结果

                # Case 2: 最终回答
                else:
                    final_answer = message.content
                    logger.info("Agent finished.")

                    # --- 返回结构化数据 ---
                    return {
                        "text": final_answer,
                        "sql": last_executed_sql,
                        "df": last_execution_df
                    }

            except Exception as e:
                logger.error(f"Agent execution error: {e}")
                return {
                    "text": f"Agent met an error: {e}",
                    "sql": None,
                    "df": None
                }

        return {
            "text": "Error: Maximum turns reached without a final answer.",
            "sql": last_executed_sql,
            "df": last_execution_df
        }


agent = TextToSQLAgent()