-- 昆明景点信息总表
CREATE TABLE IF NOT EXISTS `kunming_scenic_spots` (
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
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='昆明核心景点信息总表（含详细字段）';

INSERT INTO `kunming_scenic_spots`
(`spot_name`, `pinyin_name`, `location`, `district`, `opening_hours`, `ticket_price`, `ticket_note`, `category`, `traffic`, `description`)
VALUES
('滇池', 'Dianchi', '昆明市西山区滇池路', '西山区', '全天开放', 0.00, '免费，海埂大坝喂海鸥', '高原湖泊', '地铁5号线渔户村站', '云南最大淡水湖，冬季红嘴鸥超多。【周边推荐美食】过桥米线、汽锅鸡、野生菌、鲜花饼。'),
('石林', 'Shilin', '昆明市石林彝族自治县', '石林县', '08:00-18:00', 130.00, '观光车另收费', '喀斯特地貌', '昆明东部客运站大巴', '世界自然遗产，石头森林，雄奇壮观。【周边推荐美食】彝家风味、乳饼、野生菌。'),
('翠湖公园', 'Cuihu Gongyuan', '昆明市五华区翠湖南路', '五华区', '全天开放', 0.00, '免费，市区绿肺', '城市公园', '地铁2号线翠湖站', '昆明市区核心公园，四季如春，荷花绝美。【周边推荐美食】过桥米线、豆花米线、鲜花饼。'),
('云南民族村', 'Yunnan Minzu Cun', '昆明市西山区滇池路1310号', '西山区', '08:30-18:00', 90.00, '学生半价', '民俗景区', '地铁5号线民族村站', '26个民族村寨，一站式体验云南民族风情。【周边推荐美食】各民族小吃、手抓饭、鲜花饼。'),
('官渡古镇', 'Guandu Guzhen', '昆明市官渡区官渡街', '官渡区', '全天开放', 0.00, '免费古镇', '历史古镇', '地铁1号线官渡古镇站', '千年古镇，古寺、古塔、古街。【周边推荐美食】官渡粑粑、过桥米线、豆花。');