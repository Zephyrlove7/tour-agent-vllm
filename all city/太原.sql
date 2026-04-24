-- 太原景点信息总表
CREATE TABLE IF NOT EXISTS `taiyuan_scenic_spots` (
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
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='太原核心景点信息总表';

INSERT INTO `taiyuan_scenic_spots`
(`spot_name`, `pinyin_name`, `location`, `district`, `opening_hours`, `ticket_price`, `ticket_note`, `category`, `traffic`, `description`)
VALUES
('晋祠', 'Jin Ci', '太原市晋源区晋祠镇', '晋源区', '08:00-18:00', 80.00, '山西小江南', '古建筑', '公交308路晋祠站', '中国现存最早皇家园林，古建三绝。【周边推荐美食】刀削面、过油肉、莜面栲栳栳。'),
('太原古县城', 'Taiyuan Gu Xiancheng', '太原市晋源区太原古县城', '晋源区', '全天开放', 0.00, '免费古城', '古城', '公交79路古县城站', '明代古城，影视取景地，夜景震撼。【周边推荐美食】面食、碗托、平遥牛肉。'),
('迎泽公园', 'Yingze Gongyuan', '太原市迎泽区迎泽大街', '迎泽区', '全天开放', 0.00, '免费市中心公园', '城市公园', '地铁1号线大南门站', '太原最大公园，湖景优美，休闲胜地。【周边推荐美食】面皮、羊汤、丸子汤。'),
('双塔寺', 'Shuang Ta Si', '太原市迎泽区郝庄镇', '迎泽区', '08:00-17:00', 30.00, '太原地标', '古塔', '公交812路双塔寺站', '明代双塔，太原城市标志。【周边推荐美食】面食、头脑、稍梅。'),
('柳巷步行街', 'Liuxiang Buxingjie', '太原市迎泽区柳巷', '迎泽区', '全天开放', 0.00, '免费商业街', '商业街区', '地铁1号线柳巷站', '太原最繁华商圈，小吃购物一体。【周边推荐美食】沾串、面皮、羊肉汤、油糕。');