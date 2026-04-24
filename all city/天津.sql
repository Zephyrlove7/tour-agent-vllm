-- 天津景点信息总表
CREATE TABLE IF NOT EXISTS `tianjin_scenic_spots` (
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
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='天津核心景点信息总表';

INSERT INTO `tianjin_scenic_spots`
(`spot_name`, `pinyin_name`, `location`, `district`, `opening_hours`, `ticket_price`, `ticket_note`, `category`, `traffic`, `description`)
VALUES
('天津之眼', 'Tianjin Zhi Yan', '天津市红桥区三岔河口', '红桥区', '09:30-21:30', 80.00, '摩天轮门票', '城市地标', '地铁1号线西北角站', '世界唯一建在桥上的摩天轮，夜景绝美。【周边推荐美食】煎饼果子、狗不理包子、耳朵眼炸糕、嘎巴菜。'),
('五大道', 'Wu Da Dao', '天津市和平区五大道', '和平区', '全天开放', 0.00, '免费，欧式建筑群', '历史街区', '地铁1号线小白楼站', '万国建筑博览，小洋楼云集，拍照绝佳。【周边推荐美食】天津菜、锅塌里脊、老豆腐。'),
('古文化街', 'Gu Wenhua Jie', '天津市南开区古文化街', '南开区', '全天开放', 0.00, '免费民俗街', '文化街区', '地铁2号线东南角站', '津门故里，杨柳青年画、泥人张、小吃集中。【周边推荐美食】熟梨糕、糖画、麻花、茶汤。'),
('意式风情街', 'Yishi Fengqing Jie', '天津市河北区进步道', '河北区', '全天开放', 0.00, '免费欧式街区', '风情街区', '地铁2号线建国道站', '原意大利租界，建筑浪漫，西餐酒吧多。【周边推荐美食】意大利餐、披萨、意面、冰淇淋。'),
('津湾广场', 'Jinwan Guangchang', '天津市和平区海河河畔', '和平区', '全天开放', 0.00, '免费夜景', '城市地标', '地铁3号线津湾广场站', '欧式建筑，海河夜景，天津门面担当。【周边推荐美食】海鲜、津菜、烤鸭、小吃。');