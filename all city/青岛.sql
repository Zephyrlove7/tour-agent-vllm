-- 青岛景点信息总表
CREATE TABLE IF NOT EXISTS `qingdao_scenic_spots` (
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
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='青岛核心景点信息总表（含详细字段）';

INSERT INTO `qingdao_scenic_spots`
(`spot_name`, `pinyin_name`, `location`, `district`, `opening_hours`, `ticket_price`, `ticket_note`, `category`, `traffic`, `description`)
VALUES
('栈桥', 'Zhanqiao', '青岛市市南区太平路12号', '市南区', '全天开放', 0.00, '免费，回澜阁另收费', '海滨地标', '地铁3号线青岛站', '青岛象征，海边长桥，喂海鸥胜地。【周边推荐美食】海鲜、鲅鱼饺子、青岛啤酒、烤鱿鱼。'),
('八大关', 'Badaguan', '青岛市市南区山海关路', '市南区', '全天开放', 0.00, '免费，万国建筑群', '欧式街区', '地铁3号线中山公园站', '20多个国家建筑，四季风景如画。【周边推荐美食】海鲜、青岛老酸奶、锅贴。'),
('五四广场', 'Wusi Guangchang', '青岛市市南区东海西路', '市南区', '全天开放', 0.00, '免费，灯光秀', '城市地标', '地铁3号线五四广场站', '青岛新中心，五月的风雕塑，夜景超美。【周边推荐美食】海鲜大排档、啤酒、烧烤。'),
('崂山', 'Lao Shan', '青岛市崂山区崂山风景区', '崂山区', '06:00-18:00', 90.00, '观光车另收费', '山海景区', '地铁11号线崂山站', '海上第一名山，山海一体，道教名山。【周边推荐美食】崂山农家宴、海鲜、绿茶、山野菜。'),
('台东步行街', 'Taidong Buxingjie', '青岛市市北区台东一路', '市北区', '全天开放', 0.00, '免费美食街', '美食街区', '地铁1号线台东站', '青岛最热闹小吃街，本地人最爱。【周边推荐美食】烤鱿鱼、炸串、海鲜、锅贴。');