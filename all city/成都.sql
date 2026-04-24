-- 成都景点信息总表
CREATE TABLE IF NOT EXISTS `chengdu_scenic_spots` (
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
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='成都景点信息总表';

INSERT INTO `chengdu_scenic_spots`
(`spot_name`, `pinyin_name`, `location`, `district`, `opening_hours`, `ticket_price`, `ticket_note`, `category`, `traffic`, `description`)
VALUES
('成都大熊猫繁育研究基地', 'Daxiongmao Jidi', '成都市成华区外北熊猫大道1375号', '成华区', '07:30-18:00', 55.00, '需提前预约', '动物园', '地铁3号线熊猫大道站', '全球最大熊猫基地，看幼年熊猫超可爱，必打卡。【周边推荐美食】火锅、串串、担担面、龙抄手、钟水饺。'),
('宽窄巷子', 'Kuanzhai Xiangzi', '成都市青羊区同仁路', '青羊区', '全天开放', 0.00, '免费', '古街街区', '地铁4号线宽窄巷子站', '清代古街，川西民居风格，文艺小店、茶馆、小吃超多。【周边推荐美食】三大炮、糖油果子、蛋烘糕、盖碗茶、川味小吃。'),
('锦里古街', 'Jinli', '成都市武侯区武侯祠大街', '武侯区', '全天开放', 0.00, '免费', '民俗街区', '地铁3号线高升桥站', '西蜀第一街，夜景绝美，三国文化浓郁。【周边推荐美食】张飞牛肉、酸辣粉、豆花、兔头、火锅。'),
('武侯祠', 'Wuhouci', '成都市武侯区武侯祠大街231号', '武侯区', '08:00-18:00', 50.00, '三国圣地', '历史古迹', '地铁3号线高升桥站', '中国唯一君臣合祀祠庙，诸葛亮纪念地。【周边推荐美食】串串香、冒菜、冰粉、锅盔。'),
('春熙路', 'Chunxi Lu', '成都市锦江区春熙路', '锦江区', '全天开放', 0.00, '免费', '商业街区', '地铁2/3号线春熙路站', '成都最繁华商圈，购物美食娱乐一体。【周边推荐美食】IFS熊猫、火锅、奶茶、麻辣小吃。');