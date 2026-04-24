-- 银川景点信息总表
CREATE TABLE IF NOT EXISTS `yinchuan_scenic_spots` (
    `id` INT UNSIGNED AUTO_INCREMENT COMMENT '自增主键ID（无业务意义）' ,
    `spot_name` VARCHAR(100) NOT NULL COMMENT '景点名称（唯一）',
    `pinyin_name` VARCHAR(200) DEFAULT '' COMMENT '景点拼音',
    `location` VARCHAR(200) NOT NULL COMMENT '详细地址',
    `district` VARCHAR(50) NOT NULL COMMENT '所属行政区',
    `opening_hours` VARCHAR(300) NOT NULL COMMENT '开放时间',
    `ticket_price` DECIMAL(10,2) DEFAULT 0.00 COMMENT '门票价格',
    `ticket_note` VARCHAR(300) DEFAULT '' COMMENT '门票备注',
    `category` VARCHAR(50) NOT NULL COMMENT '景点类别',
    `traffic` VARCHAR(500) DEFAULT '' COMMENT '交通方式',
    `description` TEXT COMMENT '景点简介（含周边美食）',
    `created_at` TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    `updated_at` TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    PRIMARY KEY (`id`),
    UNIQUE KEY `uk_spot_name` (`spot_name`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='银川核心景点信息总表';

INSERT INTO `yinchuan_scenic_spots`
(`spot_name`, `pinyin_name`, `location`, `district`, `opening_hours`, `ticket_price`, `ticket_note`, `category`, `traffic`, `description`)
VALUES
('镇北堡西部影城', 'Zhenbeibao Yingcheng', '银川市西夏区镇北堡镇', '西夏区', '08:00-18:00', 80.00, '星爷大话西游取景地', '影视基地', '公交游3路影城站', '中国十大影视基地，荒漠古堡，原汁原味。【周边推荐美食】手抓羊肉、羊杂碎、凉皮、蒿子面。'),
('沙湖', 'Sha Hu', '银川市石嘴山市平罗县', '平罗县', '08:00-18:00', 60.00, '沙水共生奇观', '自然景区', '银川客运站大巴', '湖水、沙漠、芦苇、飞鸟，塞上江南。【周边推荐美食】鱼宴、羊肉、沙湖大鱼头。'),
('西夏王陵', 'Xixia Wangling', '银川市西夏区贺兰山东麓', '西夏区', '08:00-18:00', 95.00, '东方金字塔', '历史遗址', '公交游1路王陵站', '西夏帝王陵园，神秘历史，震撼壮观。【周边推荐美食】羊肉、凉皮、面食、西夏宴。'),
('览山公园', 'Lanshan Gongyuan', '银川市金凤区亲水北大街', '金凤区', '全天开放', 0.00, '免费日落胜地', '城市公园', '公交19路览山公园站', '银川最美日落打卡地，罗马柱建筑。【周边推荐美食】烧烤、羊杂碎、凉皮、甜醅。'),
('怀远观光夜市', 'Huaiyuan Yeshi', '银川市西夏区怀远路', '西夏区', '18:00-24:00', 0.00, '免费网红夜市', '美食街区', '公交102路怀远站', '西北超火夜市，小吃云集。【周边推荐美食】辣糊糊、烤蛋、羊蹄、卷凉皮。');