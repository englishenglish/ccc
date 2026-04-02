/*
 Navicat Premium Data Transfer

 Source Server         : xinxu
 Source Server Type    : MySQL
 Source Server Version : 80027
 Source Host           : localhost:3306
 Source Schema         : mymanage2

 Target Server Type    : MySQL
 Target Server Version : 80027
 File Encoding         : 65001

 Date: 26/11/2024 17:44:40
*/

SET NAMES utf8mb4;
SET FOREIGN_KEY_CHECKS = 0;

-- ----------------------------
-- Records of MMS_area
-- ----------------------------
BEGIN;
INSERT INTO `MMS_area` (`id`, `area_title`) VALUES (2, '上海'), (5, '北京'), (1, '合肥'), (6, '昆明'), (4, '武汉'), (3, '西安');
COMMIT;

-- ----------------------------
-- Records of MMS_area_teacher
-- ----------------------------
BEGIN;
INSERT INTO `MMS_area_teacher` (`id`, `area_id`, `user_id`) VALUES (30, 1, 1), (40, 1, 2), (56, 1, 3), (25, 1, 4), (45, 1, 5), (62, 1, 6), (31, 2, 1), (41, 2, 2), (57, 2, 3), (26, 2, 4), (32, 3, 1), (42, 3, 2), (58, 3, 3), (63, 3, 6), (33, 4, 1), (43, 4, 2), (59, 4, 3), (34, 5, 1), (44, 5, 2), (49, 6, 1), (50, 6, 2);
COMMIT;

-- ----------------------------
-- Records of MMS_demandcategory
-- ----------------------------
BEGIN;
INSERT INTO `MMS_demandcategory` (`id`, `category_title`) VALUES (1, '语种类'), (2, '大模型类'), (3, '常规'), (4, '寰语'), (5, '调研类'), (6, '计算机类');
COMMIT;

-- ----------------------------
-- Records of MMS_departmentgroup
-- ----------------------------
BEGIN;
INSERT INTO `MMS_departmentgroup` (`id`, `group_title`) VALUES (1, '语音合成组'), (2, '多语种合成组'), (3, '语音识别组'), (4, '语音翻译组');
COMMIT;

-- ----------------------------
-- Records of MMS_departmentgroup_teacher
-- ----------------------------
BEGIN;
INSERT INTO `MMS_departmentgroup_teacher` (`id`, `departmentgroup_id`, `user_id`) VALUES (25, 1, 1), (33, 1, 2), (42, 1, 3), (22, 1, 4), (46, 1, 6), (26, 2, 1), (34, 2, 2), (43, 2, 3), (23, 2, 4), (47, 2, 6), (27, 3, 1), (35, 3, 2), (37, 3, 5), (28, 4, 1), (36, 4, 2);
COMMIT;

-- ----------------------------
-- Records of MMS_intern
-- ----------------------------
BEGIN;
INSERT INTO `MMS_intern` (`id`, `create_time`, `update_time`, `is_delete`, `name`, `edu_bg`, `major`, `grade`, `school`, `stu_home`, `phone_number`, `status`, `email`, `number`, `source`, `link`, `text_more`, `enter_time`, `exit_time`, `mentor_id`, `station`, `stu_area_id`, `stu_group_id`, `system`, `attendance_days`, `gender`, `graduation_time`, `resign_remark`, `school_area`) VALUES (4, '2024-11-12 16:33:53.882471', '2024-11-25 17:30:21.763143', 0, '许欣1', '2', '计算机', '1', 'hnnu', '安徽', '18855496962', '10', '12@12.com', '121212', '1', '2024/11/22/1.docx', '1212455671212', '2024-11-09', '2024-12-12', 6, '日语资源制作', 1, 2, '1', 5, '1', '2024-11-30', '12121212121212', '安徽'), (5, '2024-11-13 11:35:48.171618', '2024-11-15 16:20:08.066060', 0, 'xx1', '2', '计算机', '1', 'hnnu', '安徽', '18855496962', '10', '12@12.com', '121212', '1', '', '', '2024-11-13', '2024-12-31', 1, '日语资源制作', 2, 1, '1', 5, '1', '2025-01-30', '', '安徽'), (6, '2024-11-13 14:21:23.199075', '2024-11-22 11:22:08.308601', 0, 'xx3', '2', '计算机', '3', 'hnnu', '安徽', '18855496962', '10', '12@12.com', '121212', '1', '', '', '2024-11-13', '2024-11-23', 1, '韩语资源制作', 1, 1, '1', 5, '1', '2024-11-29', '', '安徽'), (7, '2024-11-13 15:26:42.873001', '2024-11-22 17:27:10.665919', 0, 'ss2', '3', '计算机', '5', 'hnnu', '安徽', '18855496962', '10', '12@12.com', '121212', '1', '', '1212', '2024-11-14', '2024-11-14', 6, '日语资源制作', 5, 2, '1', 5, '1', '2024-11-22', '', '安徽'), (8, '2024-11-15 10:15:49.630137', '2024-11-15 14:12:38.286758', 0, 'xx4', '2', '计算机', '3', 'hnnu', '安徽', '18855496962', '10', '12@12.com', '1212', '1', '', '', '2024-11-15', '2024-11-30', 1, '韩语资源制作', 2, 2, '1', 5, '1', '2024-12-13', '', '安徽'), (9, '2024-11-15 14:53:41.742030', '2024-11-22 18:19:18.964448', 0, 'hc', '2', '计算机', '3', 'hnnu', '安徽', '18855496962', '0', '12@12.com', NULL, '1', '', '1212', '2024-11-15', '2024-12-15', NULL, NULL, NULL, NULL, NULL, 5, '1', '2025-01-03', '', '安徽'), (10, '2024-11-20 08:55:24.461798', '2024-11-22 18:18:36.694311', 0, 'hefei1', '1', '计算机', '2', 'hhn', '安徽', '18855496962', '10', '12@12.com', '121212', '2', '', '1213121', '2024-11-02', '2024-12-12', 1, '日语资源制作', 1, 1, '1', 5, '1', '2024-11-30', '', '安徽'), (11, '2024-11-21 10:23:38.557113', '2024-11-21 10:26:55.834224', 0, 'xx10', '1', '计算机', '5', 'hnnu', '安徽', '18855496962', '2', '12@12.com', '121212', '1', '2024/11/21/1_vsjvnw9.docx', '', '2024-11-16', '2024-11-29', 1, '韩语资源制作', 5, 1, '1', 5, '1', '2024-11-30', '', '安徽');
COMMIT;

-- ----------------------------
-- Records of MMS_module
-- ----------------------------
BEGIN;
INSERT INTO `MMS_module` (`id`, `module_title`, `category_id`) VALUES (1, '日语资源制作', 1), (2, '韩语资源制作', 1), (3, '俄语资源制作', 1), (4, '德语资源制作', 1), (5, '泰语资源制作', 1), (6, '法语资源制作', 1), (7, '波斯语资源制作', 1), (8, '马来语资源制作', 1), (9, '印尼语资源制作', 1), (10, '意大利语资源制作', 1), (11, '西班牙语资源制作', 1), (12, '阿拉伯语资源制作', 1), (13, '越南语资源制作', 1), (14, '葡萄牙语资源制作', 1), (15, '印地语资源制作', 1), (16, '荷兰语资源制作', 1), (17, '英文资源制作', 1), (18, '中文资源制作', 1), (19, '广州粤语资源制作', 1), (20, '香港粤语资源制作', 1), (21, '希伯来语资源制作', 1), (22, '老挝语资源制作', 1), (23, '芬兰语资源制作', 1), (24, '阿语资源制作', 1), (25, '立陶宛语资源制作', 1), (26, '塔吉克语资源制作', 1), (27, '斯洛伐克语资源制作', 1), (28, '克罗地亚语资源制作', 1), (29, '斯洛文尼亚语资源制作', 1), (30, '拉脱维亚语资源制作', 1), (31, '英语笔译', 1), (32, '日语笔译', 1), (33, '大模型-数据筛选', 2), (34, '大模型-英文高优筛选', 2), (35, '大模型-办公资源制作', 2), (36, '大模型-端到端资源制作', 2), (37, '大模型-角色标注', 2), (38, '大模型-音频属性标注', 2), (39, '大模型-对话回复风格标注', 2), (40, '超拟人-英语口语转写', 2), (41, '超拟人-中文口语转写', 2), (42, '超拟人-英文书面语', 2), (43, '超拟人-中文书面语', 2), (44, '超拟人-英文副语言', 2), (45, '超拟人-中文副语言', 2), (46, '超拟人-目标库情感标注', 2), (47, '超拟人-英语音频剪辑', 2), (48, '音频与文本分析', 3), (49, '小说对话旁白校验', 3), (50, '中文音频转写', 3), (51, '录音师助理', 3), (52, '中文前端校对', 3), (53, '录音文本', 3), (54, '拼音校对', 3), (55, '英文韵律标注', 3), (56, '中文韵律标注', 3), (57, '虚拟形象', 3), (58, '效果评测', 3), (59, '超拟人-情感风格标注（寰语）', 4), (60, '录音师助理（寰语）', 4), (61, '产品调研', 5), (62, '大模型调研', 5), (63, '多语种前瞻调研', 5), (64, '数据处理', 6), (65, '数据分析', 6), (66, '祖鲁语资源制作', 1), (67, '僧伽罗语资源制作', 1), (68, '招聘', 3), (69, '音效标注', 3);
COMMIT;

-- ----------------------------
-- Records of MMS_monthdemand
-- ----------------------------
BEGIN;
INSERT INTO `MMS_monthdemand` (`id`, `year_2024_11`, `year_2024_12`, `year_2025_1`, `year_2025_2`, `year_2025_3`, `year_2025_4`, `year_2025_5`, `year_2025_6`, `year_2025_7`, `year_2025_8`, `year_2025_9`, `year_2025_10`, `year_2025_11`, `year_2025_12`, `year_2026_1`, `year_2026_2`, `year_2026_3`, `year_2026_4`, `year_2026_5`, `year_2026_6`, `year_2026_7`, `year_2026_8`, `year_2026_9`, `year_2026_10`, `year_2026_11`, `year_2026_12`, `requirement_id`) VALUES (1, 4, 4, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 4), (2, 4, 4, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 5), (3, 2, 2, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 6), (4, 3, 3, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 7), (5, 2, 2, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 8), (6, 2, 2, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 9), (7, 3, 3, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 10), (8, 3, 3, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 11), (9, 3, 3, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 12), (10, 3, 3, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 13), (11, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 14), (12, 2, 2, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 15);
COMMIT;

-- ----------------------------
-- Records of MMS_requirement
-- ----------------------------
BEGIN;
INSERT INTO `MMS_requirement` (`id`, `create_time`, `update_time`, `is_delete`, `system`, `total_task`, `per_production`, `expected_major`, `major_add`, `isLargeModel`, `job_content`, `job_requirements`, `salary`, `start_time`, `end_time`, `isRefresh`, `area_id`, `group_id`, `mentor_id`, `data_difficulty`, `demand_category`, `demand_priority`, `demand_subcategory`, `edu_bg`, `investment_direction`, `station`, `job_responsibilities`, `demand_tag`) VALUES (4, '2024-11-19 17:01:10.521491', '2024-11-26 12:57:18.288657', 0, '1', '1', '1', '0', '1', '1', '1', '1', '1900', '2024-11-08', '2024-11-23', '1', 1, 1, 1, '1', '8', '1', '1', '1', '1', '日语资源制作', '1', '合成文本类资源/数据标注/1-语音/合肥/通用/困难'), (5, '2024-11-19 17:47:43.694024', '2024-11-26 12:57:41.152834', 0, '1', '1', '1', '0', '1', '2', '1', '1', '1900', '2024-11-16', '2025-01-08', '1', 1, 1, 1, '1', '8', '1', '1', '1', '1', '日语资源制作', '1', '合成文本类资源/数据标注/1-语音/合肥/通用/困难'), (6, '2024-11-19 18:19:47.950680', '2024-11-26 13:25:09.021001', 0, '2', '1', '1', '1', '1', '1', '1', '1', '1900', '2024-11-08', '2024-11-30', '1', 1, 2, 6, '1', '8', '1', '1', '2', '1', '日语资源制作', '1', '合成文本类资源/数据标注/1-语音/合肥/中文相关专业/困难'), (7, '2024-11-19 18:32:50.023957', '2024-11-26 12:57:53.051552', 0, '1', '1', '1', '0', '1', '1', '1', '1', '1900', '2024-11-09', '2024-11-30', '1', 3, 1, 6, '1', '8', '1', '1', '1', '1', '日语资源制作', '1', '合成文本类资源/数据标注/1-语音/西安/通用/困难'), (8, '2024-11-20 09:30:56.002711', '2024-11-26 12:57:55.527003', 0, '1', '1', '1', '6', '1', '2', '1', '1', '1900', '2024-11-09', '2024-12-21', '1', 1, 1, 1, '1', '8', '1', '1', '1', '1', '数据处理', '1', '合成文本类资源/数据标注/1-语音/合肥/计算机专业/困难'), (9, '2024-11-20 12:06:35.665520', '2024-11-26 12:58:03.887828', 0, '1', '1', '1', '0', '1', '1', '1', '1', '1900', '2024-11-09', '2024-11-30', '1', 1, 1, 6, '1', '8', '1', '1', '1', '1', '日语资源制作', '1', '合成文本类资源/数据标注/1-语音/合肥/通用/困难'), (10, '2024-11-20 12:06:50.004759', '2024-11-26 12:58:06.283452', 0, '1', '1', '1', '0', '1', '1', '1', '1', '1900', '2024-11-09', '2024-11-30', '1', 3, 1, 6, '1', '8', '1', '1', '1', '1', '日语资源制作', '1', '合成文本类资源/数据标注/1-语音/西安/通用/困难'), (11, '2024-11-20 12:10:18.308339', '2024-11-26 12:58:08.514011', 0, '1', '1', '1', '0', '1', '1', '1', '1', '1900', '2024-11-08', '2024-11-23', '2', 1, 1, 1, '1', '8', '1', '1', '1', '1', '日语资源制作', '1', '合成文本类资源/数据标注/1-语音/合肥/通用/困难'), (12, '2024-11-20 12:18:22.581777', '2024-11-26 12:58:10.798395', 0, '1', '1', '1', '0', '1', '1', '1', '1', '1900', '2024-11-08', '2024-11-23', '1', 2, 1, 1, '1', '8', '1', '1', '1', '1', '日语资源制作', '1', '合成文本类资源/数据标注/1-语音/上海/通用/困难'), (13, '2024-11-20 12:19:22.102256', '2024-11-26 12:58:13.058564', 0, '1', '1', '1', '0', '1', '1', '1', '1', '1900', '2024-11-09', '2024-11-30', '1', 1, 1, 6, '1', '8', '1', '1', '1', '1', '日语资源制作', '1', '合成文本类资源/数据标注/1-语音/合肥/通用/困难'), (14, '2024-11-22 15:13:09.140942', '2024-11-26 12:58:19.755475', 0, '1', '1', '1', '0', '1', '1', '1', '1', '1900', '2024-11-28', '2024-11-30', '1', 1, 2, 6, '1', '8', '1', '1', '1', '1', '日语资源制作', '1', '合成文本类资源/数据标注/1-语音/合肥/通用/困难'), (15, '2024-11-26 10:44:33.658763', '2024-11-26 12:58:17.347809', 0, '1', '1', '1', '0', '1', '1', '1', '1', '1900', '2024-11-22', '2024-11-30', '1', 3, 1, 1, '1', '8', '1', '1', '1', '1', '日语资源制作', '1', '合成文本类资源/数据标注/1-语音/西安/通用/困难');
COMMIT;

-- ----------------------------
-- Records of MMS_user
-- ----------------------------
BEGIN;
INSERT INTO `MMS_user` (`id`, `password`, `last_login`, `is_superuser`, `create_time`, `update_time`, `is_delete`, `username`, `username_number`, `origin_password`, `is_active`, `is_staff`) VALUES (1, 'pbkdf2_sha256$180000$FFid26ydmvPh$YIXXIvWc9Z5x/7cY5QR2uFnfV3yTFxkAhcS/QzCtZAw=', '2024-11-26 13:26:35.691830', 1, '2024-11-04 17:23:02.781068', '2024-11-15 11:38:31.998691', 0, 'mxchen3', 'mxchen3', 'yuyinmxchen3@', 1, 1), (2, 'pbkdf2_sha256$180000$aAP1PvjDEdrS$aY0HHssL+Mal1ZkADRpMUmR+5rVfP/BH6b9Lqo/xY90=', '2024-11-05 10:09:37.778523', 1, '2024-11-05 09:52:36.848031', '2024-11-15 11:39:28.351687', 0, 'yuyin', 'yuyin', 'yuyindanliu2@', 1, 1), (3, 'pbkdf2_sha256$180000$vSe8RYYR8S8f$5NPCgnndjVH7NeKXlwcQYlxiFUVFmVI8mCvUG5ZDmn0=', '2024-11-05 18:10:45.549208', 1, '2024-11-05 10:08:43.207977', '2024-11-21 17:03:44.741651', 0, 'hecheng', 'hecheng', 'hecheng123@', 1, 0), (4, 'pbkdf2_sha256$180000$DGIYQzDZSebQ$OpriG5zCp+K1xBluWtZf+z6vUoUk4+SoMCRyoQ/PCbE=', '2024-11-20 10:34:54.450873', 1, '2024-11-05 10:20:51.121268', '2024-11-05 10:21:08.645500', 0, 'hechengsxs', 'hechengsxs', 'hechengsxs123@', 1, 0), (5, 'pbkdf2_sha256$180000$PvfzvCUdcB38$RpaFmTXpQniMAAwUFSGL4Ox5fk5HeZ0T0OfBqy3LUOA=', '2024-11-15 11:33:13.527884', 1, '2024-11-06 10:41:24.887854', '2024-11-15 11:39:49.838900', 0, 'shibie', 'shibie', 'shibie123', 0, 0), (6, 'pbkdf2_sha256$180000$Ndr2JGSDHjId$dXlKpTkGgw1P+JC17ABS//EKrfdFE8laQNupRxPbZN8=', '2024-11-26 13:22:37.345811', 0, '2024-11-19 18:07:26.104882', '2024-11-26 13:27:56.795190', 0, '许欣', 'xinxu16', '770', 1, 0);
COMMIT;

-- ----------------------------
-- Records of MMS_user_groups
-- ----------------------------
BEGIN;
COMMIT;

-- ----------------------------
-- Records of MMS_user_user_permissions
-- ----------------------------
BEGIN;
COMMIT;

-- ----------------------------
-- Records of auth_group
-- ----------------------------
BEGIN;
COMMIT;

-- ----------------------------
-- Records of auth_group_permissions
-- ----------------------------
BEGIN;
COMMIT;

-- ----------------------------
-- Records of auth_permission
-- ----------------------------
BEGIN;
INSERT INTO `auth_permission` (`id`, `name`, `content_type_id`, `codename`) VALUES (1, 'Can add log entry', 1, 'add_logentry'), (2, 'Can change log entry', 1, 'change_logentry'), (3, 'Can delete log entry', 1, 'delete_logentry'), (4, 'Can view log entry', 1, 'view_logentry'), (5, 'Can add permission', 2, 'add_permission'), (6, 'Can change permission', 2, 'change_permission'), (7, 'Can delete permission', 2, 'delete_permission'), (8, 'Can view permission', 2, 'view_permission'), (9, 'Can add group', 3, 'add_group'), (10, 'Can change group', 3, 'change_group'), (11, 'Can delete group', 3, 'delete_group'), (12, 'Can view group', 3, 'view_group'), (13, 'Can add content type', 4, 'add_contenttype'), (14, 'Can change content type', 4, 'change_contenttype'), (15, 'Can delete content type', 4, 'delete_contenttype'), (16, 'Can view content type', 4, 'view_contenttype'), (17, 'Can add session', 5, 'add_session'), (18, 'Can change session', 5, 'change_session'), (19, 'Can delete session', 5, 'delete_session'), (20, 'Can view session', 5, 'view_session'), (21, 'Can add user', 6, 'add_user'), (22, 'Can change user', 6, 'change_user'), (23, 'Can delete user', 6, 'delete_user'), (24, 'Can view user', 6, 'view_user'), (25, 'Can add department group', 7, 'add_departmentgroup'), (26, 'Can change department group', 7, 'change_departmentgroup'), (27, 'Can delete department group', 7, 'delete_departmentgroup'), (28, 'Can view department group', 7, 'view_departmentgroup'), (29, 'Can add area', 8, 'add_area'), (30, 'Can change area', 8, 'change_area'), (31, 'Can delete area', 8, 'delete_area'), (32, 'Can view area', 8, 'view_area'), (33, 'Can add module', 9, 'add_module'), (34, 'Can change module', 9, 'change_module'), (35, 'Can delete module', 9, 'delete_module'), (36, 'Can view module', 9, 'view_module'), (37, 'Can add demand category', 10, 'add_demandcategory'), (38, 'Can change demand category', 10, 'change_demandcategory'), (39, 'Can delete demand category', 10, 'delete_demandcategory'), (40, 'Can view demand category', 10, 'view_demandcategory'), (41, 'Can add intern', 11, 'add_intern'), (42, 'Can change intern', 11, 'change_intern'), (43, 'Can delete intern', 11, 'delete_intern'), (44, 'Can view intern', 11, 'view_intern'), (45, 'Can add requirement', 12, 'add_requirement'), (46, 'Can change requirement', 12, 'change_requirement'), (47, 'Can delete requirement', 12, 'delete_requirement'), (48, 'Can view requirement', 12, 'view_requirement'), (49, 'Can add month demand', 13, 'add_monthdemand'), (50, 'Can change month demand', 13, 'change_monthdemand'), (51, 'Can delete month demand', 13, 'delete_monthdemand'), (52, 'Can view month demand', 13, 'view_monthdemand');
COMMIT;

-- ----------------------------
-- Records of django_admin_log
-- ----------------------------
BEGIN;
INSERT INTO `django_admin_log` (`id`, `action_time`, `object_id`, `object_repr`, `action_flag`, `change_message`, `content_type_id`, `user_id`) VALUES (1, '2024-11-04 17:32:02.149369', '5', 'DepartmentGroup object (5)', 1, '[{\"added\": {}}]', 7, 1), (2, '2024-11-04 17:32:42.540352', '5', 'DepartmentGroup object (5)', 3, '', 7, 1), (3, '2024-11-06 10:42:42.013334', '5', 'Area object (5)', 1, '[{\"added\": {}}]', 8, 1), (4, '2024-11-21 16:52:07.675911', '6', '昆明', 1, '[{\"added\": {}}]', 8, 1), (5, '2024-11-22 15:40:18.196446', '66', '祖鲁语资源制作', 1, '[{\"added\": {}}]', 9, 1), (6, '2024-11-22 15:40:37.996550', '67', '僧伽罗语资源制作', 1, '[{\"added\": {}}]', 9, 1), (7, '2024-11-22 15:40:54.573189', '68', '招聘', 1, '[{\"added\": {}}]', 9, 1), (8, '2024-11-22 15:41:18.191154', '69', '音效标注', 1, '[{\"added\": {}}]', 9, 1);
COMMIT;

-- ----------------------------
-- Records of django_content_type
-- ----------------------------
BEGIN;
INSERT INTO `django_content_type` (`id`, `app_label`, `model`) VALUES (1, 'admin', 'logentry'), (3, 'auth', 'group'), (2, 'auth', 'permission'), (4, 'contenttypes', 'contenttype'), (8, 'MMS', 'area'), (10, 'MMS', 'demandcategory'), (7, 'MMS', 'departmentgroup'), (11, 'MMS', 'intern'), (9, 'MMS', 'module'), (13, 'MMS', 'monthdemand'), (12, 'MMS', 'requirement'), (6, 'MMS', 'user'), (5, 'sessions', 'session');
COMMIT;

-- ----------------------------
-- Records of django_migrations
-- ----------------------------
BEGIN;
INSERT INTO `django_migrations` (`id`, `app`, `name`, `applied`) VALUES (1, 'contenttypes', '0001_initial', '2024-11-04 17:06:21.372200'), (2, 'contenttypes', '0002_remove_content_type_name', '2024-11-04 17:06:21.409949'), (3, 'auth', '0001_initial', '2024-11-04 17:06:21.448797'), (4, 'auth', '0002_alter_permission_name_max_length', '2024-11-04 17:06:21.559835'), (5, 'auth', '0003_alter_user_email_max_length', '2024-11-04 17:06:21.569835'), (6, 'auth', '0004_alter_user_username_opts', '2024-11-04 17:06:21.578860'), (7, 'auth', '0005_alter_user_last_login_null', '2024-11-04 17:06:21.584253'), (8, 'auth', '0006_require_contenttypes_0002', '2024-11-04 17:06:21.585868'), (9, 'auth', '0007_alter_validators_add_error_messages', '2024-11-04 17:06:21.591257'), (10, 'auth', '0008_alter_user_username_max_length', '2024-11-04 17:06:21.597308'), (11, 'auth', '0009_alter_user_last_name_max_length', '2024-11-04 17:06:21.602720'), (12, 'auth', '0010_alter_group_name_max_length', '2024-11-04 17:06:21.613313'), (13, 'auth', '0011_update_proxy_permissions', '2024-11-04 17:06:21.618560'), (14, 'MMS', '0001_initial', '2024-11-04 17:06:21.708965'), (15, 'admin', '0001_initial', '2024-11-04 17:06:21.950342'), (16, 'admin', '0002_logentry_remove_auto_add', '2024-11-04 17:06:22.013289'), (17, 'admin', '0003_logentry_add_action_flag_choices', '2024-11-04 17:06:22.022120'), (18, 'admin', '0004_auto_20241104_1706', '2024-11-04 17:06:22.086663'), (19, 'sessions', '0001_initial', '2024-11-04 17:06:22.099185'), (20, 'MMS', '0002_demandcategory_intern_module', '2024-11-05 11:47:19.571354'), (21, 'MMS', '0003_auto_20241105_1740', '2024-11-05 17:40:41.217418'), (22, 'MMS', '0004_auto_20241106_1104', '2024-11-06 11:04:53.458471'), (23, 'MMS', '0005_auto_20241106_1438', '2024-11-06 14:38:38.287393'), (24, 'MMS', '0006_auto_20241106_1553', '2024-11-06 15:53:16.662767'), (25, 'MMS', '0007_auto_20241106_1601', '2024-11-06 16:01:22.492345'), (26, 'MMS', '0008_auto_20241106_1655', '2024-11-06 16:55:45.563763'), (27, 'MMS', '0009_auto_20241106_1727', '2024-11-06 17:27:51.718284'), (28, 'MMS', '0010_auto_20241107_1101', '2024-11-07 11:01:33.749685'), (29, 'MMS', '0011_remove_intern_ps_system_remark', '2024-11-07 11:39:10.056971'), (30, 'MMS', '0012_auto_20241107_1452', '2024-11-07 14:52:19.345342'), (31, 'MMS', '0013_monthdemand_requirement', '2024-11-12 13:35:19.579863'), (32, 'MMS', '0014_auto_20241112_1428', '2024-11-12 14:28:46.463341'), (33, 'MMS', '0015_auto_20241112_1531', '2024-11-12 15:32:02.305424'), (34, 'MMS', '0016_auto_20241112_1611', '2024-11-12 16:11:45.075513'), (35, 'MMS', '0017_auto_20241113_1700', '2024-11-13 17:00:49.538356'), (36, 'MMS', '0018_auto_20241113_1704', '2024-11-13 17:04:47.551942'), (37, 'MMS', '0019_auto_20241114_1402', '2024-11-14 14:02:59.963998'), (38, 'MMS', '0020_requirement_job_responsibilities', '2024-11-14 17:01:00.241961'), (39, 'MMS', '0021_auto_20241119_1610', '2024-11-19 16:11:03.670486'), (40, 'MMS', '0022_auto_20241126_1030', '2024-11-26 10:30:48.479999');
COMMIT;

-- ----------------------------
-- Records of django_session
-- ----------------------------
BEGIN;
INSERT INTO `django_session` (`session_key`, `session_data`, `expire_date`) VALUES ('wgiw8n4ypjgx1nofhq0etnen3nyhtugy', 'YzJjYzA0MjliZDU4NGQ3YWU3MDc0N2E5NjZhYmQyYzM0YTdlNDczZTp7Il9hdXRoX3VzZXJfaWQiOiIxIiwiX2F1dGhfdXNlcl9iYWNrZW5kIjoiZGphbmdvLmNvbnRyaWIuYXV0aC5iYWNrZW5kcy5Nb2RlbEJhY2tlbmQiLCJfYXV0aF91c2VyX2hhc2giOiJmYjY0NGVkNTczZTc2YzU1NTViNGI1MTg5ZjFiN2ZjYWI1OThiZDJmIiwiX3Nlc3Npb25fZXhwaXJ5IjowfQ==', '2024-12-10 13:26:35.693826');
COMMIT;

SET FOREIGN_KEY_CHECKS = 1;
