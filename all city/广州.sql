-- 广州景点信息总表
CREATE TABLE IF NOT EXISTS `guangzhou_scenic_spots` (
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
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='广州核心景点信息总表';

INSERT INTO `guangzhou_scenic_spots`
(`spot_name`, `pinyin_name`, `location`, `district`, `opening_hours`, `ticket_price`, `ticket_note`, `category`, `traffic`, `description`)
VALUES
('广州塔', 'Guangzhou Ta', '广州市海珠区阅江西路222号', '海珠区', '09:30-22:30（节假日延长）', 150.00, '不同观景层票价不同', '城市地标', '地铁3号线/APM线广州塔站', '小蛮腰造型，广州新地标，登高俯瞰珠江夜景。【周边推荐美食】早茶、虾饺、烧卖、肠粉、艇仔粥。'),
('陈家祠（陈氏书院）', 'Chenjia Ci', '广州市荔湾区中山七路恩龙里34号', '荔湾区', '08:30-17:30（周一闭馆）', 10.00, '学生半价，免费日可预约', '古建筑', '地铁1号线陈家祠站', '岭南建筑瑰宝，砖雕、木雕、石雕、灰塑精美绝伦。【周边推荐美食】泮溪酒家早茶、荔湾艇仔粥、云吞面、马蹄糕。'),
('北京路步行街', 'Beijing Lu', '广州市越秀区北京路', '越秀区', '全天开放', 0.00, '免费，商业街区', '商业街区', '地铁1号线公园前站', '千年古道遗址，广州传统商业中心，老字号与现代商场共存。【周边推荐美食】百花甜品、太平馆西餐厅、牛杂、鱼蛋粉。'),
('白云山', 'Baiyun Shan', '广州市白云区广园中路801号', '白云区', '06:00-21:00（夏季延长）', 5.00, '索道另收费', '自然山岳', '地铁3号线永泰站转公交', '羊城第一秀，广州的“市肺”，可登高看全城，有云台花园。【周边推荐美食】白云猪手、山水豆腐、客家酿豆腐、腊味饭。'),
('沙面岛', 'Shamian Dao', '广州市荔湾区珠江岔口白鹅潭畔', '荔湾区', '全天开放', 0.00, '免费，欧式建筑群', '异域风情', '地铁1号线黄沙站', '曾为英法租界，欧式建筑林立，咖啡馆、领事馆旧址，适合拍照。【周边推荐美食】侨美食家、沙面雪糕、东南亚菜、粤式小炒。');