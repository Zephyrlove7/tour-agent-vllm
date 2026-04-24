-- 兰州景点信息总表
CREATE TABLE IF NOT EXISTS `lanzhou_scenic_spots` (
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
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='兰州核心景点信息总表';

INSERT INTO `lanzhou_scenic_spots`
(`spot_name`, `pinyin_name`, `location`, `district`, `opening_hours`, `ticket_price`, `ticket_note`, `category`, `traffic`, `description`)
VALUES
('中山桥', 'Zhongshan Qiao', '兰州市城关区滨河路中段', '城关区', '全天开放，夜景19:00-22:00最佳', 0.00, '免费，可步行过桥看黄河', '桥梁建筑', '公交至中山桥站', '黄河第一桥，百年铁桥，连接白塔山与市区，是兰州地标。【周边推荐美食】兰州牛肉面、酿皮子、灰豆子、甜醅子。'),
('白塔山公园', 'Baita Shan Gongyuan', '兰州市城关区白塔山1号', '城关区', '06:30-19:00（夏季延长）', 0.00, '免费，登塔另收费', '山岳公园', '步行过中山桥即到', '山顶有白塔，俯瞰黄河与兰州城全景，有古建筑群。【周边推荐美食】山下牛肉面、烤羊肉、羊杂碎。'),
('黄河母亲雕像', 'Huanghe Muqin Diaoxiang', '兰州市七里河区南滨河中路', '七里河区', '全天开放', 0.00, '免费，拍照打卡点', '城市雕塑', '公交至黄河母亲站', '象征黄河哺育中华民族，是兰州的城市名片。【周边推荐美食】附近农家乐、牛肉面、浆水面。'),
('甘肃省博物馆', 'Gansusheng Bowuguan', '兰州市七里河区西津西路3号', '七里河区', '09:00-17:00（周一闭馆）', 0.00, '需预约，马踏飞燕必看', '博物馆', '地铁1号线西站什字站', '馆藏丰富，有铜奔马（马踏飞燕）、彩陶等国宝级文物。【周边推荐美食】牛肉面、羊肉泡馍、炒面片、油饼。'),
('五泉山公园', 'Wuquan Shan Gongyuan', '兰州市城关区五泉南路103号', '城关区', '06:00-19:00', 0.00, '免费，有五眼泉水，古建筑多', '山岳公园', '公交至五泉山站', '因有甘露、掬月、摸子、惠、蒙五眼泉水得名，有崇庆寺、千佛阁等。【周边推荐美食】公园门口小吃、牛肉面、馓子。');