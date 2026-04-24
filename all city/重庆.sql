-- 重庆景点信息总表
CREATE TABLE IF NOT EXISTS `chongqing_scenic_spots` (
    `id` INT UNSIGNED AUTO_INCREMENT COMMENT '自增主键ID（无业务意义）' ,
    `spot_name` VARCHAR(100) NOT NULL COMMENT '景点名称（唯一）',
    `pinyin_name` VARCHAR(200) DEFAULT '' COMMENT '景点拼音（方便检索）',
    `location` VARCHAR(200) NOT NULL COMMENT '详细地址',
    `district` VARCHAR(50) NOT NULL COMMENT '所属行政区',
    `opening_hours` VARCHAR(300) NOT NULL COMMENT '开放时间',
    `ticket_price` DECIMAL(10,2) DEFAULT 0.00 COMMENT '门票价格',
    `ticket_note` VARCHAR(300) DEFAULT '' COMMENT '门票备注',
    `category` VARCHAR(50) NOT NULL COMMENT '景点类别',
    `traffic` VARCHAR(500) DEFAULT '' COMMENT '交通方式',
    `description` TEXT COMMENT '景点简介（含周边美食）',
    `created_at` TIMESTAMP DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
    `updated_at` TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间',
    PRIMARY KEY (`id`),
    UNIQUE KEY `uk_spot_name` (`spot_name`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='重庆核心景点信息总表';

INSERT INTO `chongqing_scenic_spots`
(`spot_name`, `pinyin_name`, `location`, `district`, `opening_hours`, `ticket_price`, `ticket_note`, `category`, `traffic`, `description`)
VALUES
('洪崖洞', 'Hongyadong', '重庆市渝中区嘉陵江滨江路88号', '渝中区', '全天开放，夜景18:00-23:00最佳', 0.00, '免费，建议傍晚去看吊脚楼夜景', '民俗街区', '地铁1号线小什字站', '巴渝传统吊脚楼建筑群，依山而建，灯火璀璨如《千与千寻》场景。【周边推荐美食】重庆火锅、酸辣粉、小面、毛血旺、糍粑。'),
('解放碑', 'Jiefang Bei', '重庆市渝中区民族路177号', '渝中区', '全天开放，夜景最佳', 0.00, '免费，城市地标', '城市地标', '地铁1号线/2号线较场口站', '抗战胜利纪功碑，重庆CBD核心，商业中心，美女云集。【周边推荐美食】八一好吃街、好又来酸辣粉、山城小汤圆、抄手。'),
('长江索道', 'Changjiang Suodao', '重庆市渝中区新华路151号', '渝中区', '07:30-22:30', 20.00, '单程，往返30，可刷交通卡', '交通观光', '地铁1号线小什字站', '横跨长江的空中公共交通，是体验山城立体交通的独特方式。【周边推荐美食】索道下站附近火锅、豌豆杂酱面、油醪糟。'),
('磁器口古镇', 'Ciqikou', '重庆市沙坪坝区磁器口古镇', '沙坪坝区', '全天开放，商铺09:00-21:00', 0.00, '免费，古镇游览，小吃自费', '民俗古镇', '地铁1号线磁器口站', '千年古镇，嘉陵江边，青石板路，茶馆、小吃、手工艺品多。【周边推荐美食】陈麻花、毛血旺、千张皮、鸡杂。'),
('李子坝轻轨穿楼观景台', 'Liziba', '重庆市渝中区李子坝正街39号', '渝中区', '全天开放', 0.00, '免费看轻轨穿楼奇观', '现代景观', '地铁2号线李子坝站', '重庆轨道交通2号线穿居民楼而过，成为网红打卡点。【周边推荐美食】李子坝梁山鸡、火锅、重庆小面。');