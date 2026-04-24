-- 上海景点信息总表
CREATE TABLE IF NOT EXISTS `shanghai_scenic_spots` (
    `id` INT UNSIGNED AUTO_INCREMENT COMMENT '自增主键ID（无业务意义）' ,
    `spot_name` VARCHAR(100) NOT NULL COMMENT '景点名称（唯一）',
    `pinyin_name` VARCHAR(200) DEFAULT '' COMMENT '景点拼音（方便检索）',
    `location` VARCHAR(200) NOT NULL COMMENT '详细地址（精确到街道/门牌号）',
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
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='上海景点信息总表';

INSERT INTO `shanghai_scenic_spots`
(`spot_name`, `pinyin_name`, `location`, `district`, `opening_hours`, `ticket_price`, `ticket_note`, `category`, `traffic`, `description`)
VALUES
('外滩', 'Waitan', '上海市黄浦区中山东一路', '黄浦区', '全天开放', 0.00, '免费参观，灯光18:00-22:00', '城市地标', '地铁2/10号线南京东路站', '上海地标，万国建筑博览群，黄浦江夜景绝美，是上海必打卡景点。【周边推荐美食】南翔小笼、生煎包、本帮菜、老上海糕点、蟹粉小笼。'),
('上海迪士尼乐园', 'Disney', '上海市浦东新区川沙镇黄赵路310号', '浦东新区', '08:30-21:30', 499.00, '需提前预约，分平日/节假日票价', '主题乐园', '地铁11号线迪士尼站', '中国首座迪士尼乐园，城堡、花车巡游、烟花秀全球知名，亲子游玩首选。【周边推荐美食】迪士尼主题餐、小镇西餐、奶茶甜品、上海小笼包。'),
('豫园', 'Yuyuan', '上海市黄浦区豫园路', '黄浦区', '08:30-17:00', 40.00, '老人学生半价', '古典园林', '地铁10号线豫园站', '江南古典园林，精巧雅致，历史悠久，紧邻豫园老街。【周边推荐美食】南翔馒头店、梨膏糖、五香豆、汤包、油墩子。'),
('南京路步行街', 'Nanjinglu', '上海市黄浦区南京路', '黄浦区', '全天开放', 0.00, '免费', '商业街区', '地铁1/2/8号线人民广场站', '中华商业第一街，百货、美食、老字号云集，夜景繁华。【周边推荐美食】沈大成、鲜肉月饼、小杨生煎、蝴蝶酥。'),
('东方明珠', 'Oriental Pearl', '上海市浦东新区世纪大道1号', '浦东新区', '08:00-21:30', 199.00, '观光层分不同票价', '城市地标', '地铁2号线陆家嘴站', '上海标志性电视塔，360度俯瞰全城，夜景震撼。【周边推荐美食】陆家嘴高端餐厅、本帮菜、火锅、奶茶。');