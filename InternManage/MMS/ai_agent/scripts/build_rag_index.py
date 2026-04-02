# import sys
# import os
# from loguru import logger
#
# # Add project root to path
# sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
#
# def build_index():
#     try:
#         from rag.indexer import indexer
#         logger.info("Starting schema indexing...")
#         indexer.index_schemas()
#         logger.info("Schema indexing finished successfully.")
#     except Exception as e:
#         logger.error(f"Failed to build index: {e}")
#         raise
#
# if __name__ == "__main__":
#     build_index()


import sys
import os
from loguru import logger

# Add project root to path
project_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.append(project_root)
print(project_root)
# 加载 .env 文件
from dotenv import load_dotenv

dotenv_path = os.path.join(project_root, '.env')
if os.path.exists(dotenv_path):
    load_dotenv(dotenv_path)
    logger.info(f"Loaded .env file from {dotenv_path}")
else:
    logger.warning(f".env file not found at {dotenv_path}")


def build_index():
    try:
        # 检查环境变量
        api_key = os.getenv('DEEPSEEK_API_KEY')
        if not api_key:
            logger.error("DEEPSEEK_API_KEY environment variable is not set")
            logger.info("Please set it in .env file or as an environment variable")
            return

        logger.info(f"DEEPSEEK_API_KEY found: {api_key[:5]}...")  # 只显示前5个字符

        from ..rag.indexer import indexer
        logger.info("Starting schema indexing...")
        indexer.index_schemas()
        logger.info("Schema indexing finished successfully.")
    except Exception as e:
        logger.error(f"Failed to build index: {e}")
        raise


if __name__ == "__main__":
    build_index()