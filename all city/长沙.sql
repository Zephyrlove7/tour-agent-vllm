-- 长沙景点信息总表
CREATE TABLE IF NOT EXISTS `changsha_scenic_spots` (
    `id` INT UNSIGNED AUTO_INCREMENT COMMENT '自增主键ID（无业务意义）' ,
    `spot_name` VARCHAR(100) NOT NULL COMMENT '景点名称（唯一）',
    `pinyin_name` VARCHAR(200) DEFAULT '' COMMENT '景点拼音（方便检索）',
    `location` VARCHAR(200) NOT NULL COMMENT '详细地址（精确到街道/门牌号）',
    `district` VARCHAR(50) NOT NULL COMMENT '所属行政区（如东城区、海淀区）',
    `opening_hours` VARCHAR(300) NOT NULL COMMENT '开放时间（区分旺季/淡季/特殊闭馆）',
    `ticket_price` DECIMAL(10,2) DEFAULT 0.00 COMMENT '门票价格（元，0表示免费）',
    `ticket_note` VARCHAR(300) DEFAULT '' COMMENT '门票备注（如优惠政策、预约要求）',
    `category` VARCHAR(50) NOT NULL COMMENT '景点类别（皇家宫殿/长城/园林等）',
    `traffic` VARCHAR(500) DEFAULT '' COMMENT '交通方式（地铁/公交）',
    `description` TEXT COMMENT '景点简介（详细版）',
    `created_at` TIMESTAMP DEFAULT CURRENT_TIMESTAMP COMMENT '数据创建时间',
    `updated_at` TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '数据更新时间',
    PRIMARY KEY (`id`),
    UNIQUE KEY `uk_spot_name` (`spot_name`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='长沙核心景点信息总表（含详细字段）';

INSERT INTO `changsha_scenic_spots`
(`spot_name`, `pinyin_name`, `location`, `district`, `opening_hours`, `ticket_price`, `ticket_note`, `category`, `traffic`, `description`)
VALUES
('橘子洲', 'Juzizhou', '长沙市岳麓区橘子洲头', '岳麓区', '全天开放', 0.00, '小火车另收费', '城市地标', '地铁2号线橘子洲站', '湘江江心洲，青年毛泽东艺术雕塑地标。【周边推荐美食】臭豆腐、糖油粑粑、口味虾、茶颜悦色。'),
('岳麓山', 'Yuelu Shan', '长沙市岳麓区登高路58号', '岳麓区', '06:00-23:00', 0.00, '观光车另收费', '山岳景区', '地铁4号线湖南大学站', '中国四大书院之一岳麓书院所在地，爱晚亭超美。【周边推荐美食】湖南大学小吃街、臭豆腐、紫苏桃子姜。'),
('太平街', 'Taiping Jie', '长沙市天心区太平街', '天心区', '全天开放', 0.00, '免费美食街', '美食街区', '地铁1/2号线五一广场站', '长沙最火美食街，古色古香，小吃云集。【周边推荐美食】臭豆腐、大香肠、糖油粑粑、茶颜悦色。'),
('IFS国金中心', 'IFS', '长沙市芙蓉区解放西路188号', '芙蓉区', '10:00-22:00', 0.00, '楼顶雕塑打卡', '现代商圈', '地铁1/2号线五一广场站', '长沙网红打卡地，楼顶熊猫雕塑。【周边推荐美食】高端餐饮、奶茶、小吃。'),
('湖南省博物馆', 'Hunan Bowuyuan', '长沙市开福区东风路50号', '开福区', '09:00-17:00，周一闭馆', 0.00, '需预约，马王堆文物', '博物馆', '地铁6号线湘雅医院站', '马王堆汉墓文物，千年女尸、素纱襌衣。【周边推荐美食】米粉、臭豆腐、糖油粑粑。');