-- 西宁景点信息总表
CREATE TABLE IF NOT EXISTS `xining_scenic_spots` (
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
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='西宁核心景点信息总表';

INSERT INTO `xining_scenic_spots`
(`spot_name`, `pinyin_name`, `location`, `district`, `opening_hours`, `ticket_price`, `ticket_note`, `category`, `traffic`, `description`)
VALUES
('塔尔寺', 'Ta'er Si', '西宁市湟中区金塔路', '湟中区', '08:00-17:00', 70.00, '藏传佛教圣地', '宗教古建', '公交909路塔尔寺站', '格鲁派六大寺院之一，艺术三绝举世闻名。【周边推荐美食】手抓羊肉、酿皮、甜醅、酥油茶。'),
('东关清真大寺', 'Dongguan Qingzhen Dasi', '西宁市城东区东关大街', '城东区', '08:00-17:00', 0.00, '免费，西北最大清真寺', '宗教建筑', '公交1路东关大街站', '青海最大清真寺，建筑庄严，伊斯兰风情。【周边推荐美食】手抓饭、烤羊肉、酸奶、面片。'),
('青海湖', 'Qinghai Hu', '海南藏族自治州共和县', '共和县', '全天', 90.00, '高原蓝宝石', '湖泊', '西宁客运站大巴', '中国最大内陆湖，油菜花、湖水、蓝天绝美。【周边推荐美食】牦牛肉、酸奶、湖鱼、藏餐。'),
('南山公园', 'Nanshan Gongyuan', '西宁市城中区南山路', '城中区', '全天开放', 0.00, '免费俯瞰全城', '城市公园', '公交19路南山公园站', '西宁制高点，看全城风貌，植被茂密。【周边推荐美食】面片、酸奶、手抓羊肉。'),
('力盟步行街', 'Limeng Buxingjie', '西宁市城西区五四大街', '城西区', '全天开放', 0.00, '免费美食商圈', '商业街区', '公交2路力盟站', '西宁最潮商圈，美食、购物、娱乐。【周边推荐美食】烤羊肉、酿皮、甜醅、奶茶。');