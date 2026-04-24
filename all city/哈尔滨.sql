-- 哈尔滨景点信息总表
CREATE TABLE IF NOT EXISTS `haerbin_scenic_spots` (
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
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='哈尔滨核心景点信息总表';

INSERT INTO `haerbin_scenic_spots`
(`spot_name`, `pinyin_name`, `location`, `district`, `opening_hours`, `ticket_price`, `ticket_note`, `category`, `traffic`, `description`)
VALUES
('中央大街', 'Zhongyang Dajie', '哈尔滨市道里区中央大街', '道里区', '全天开放，夜景18:00-22:00最佳', 0.00, '免费，欧式建筑，冬季有冰雕', '商业街区', '地铁2号线中央大街站', '亚洲最长的步行街，俄式建筑林立，面包石路面，充满异域风情。【周边推荐美食】俄式红肠、大列巴、俄式西餐、锅包肉、冰糖葫芦。'),
('冰雪大世界', 'Bingxue Dashijie', '哈尔滨市松北区太阳岛西侧', '松北区', '11月底-次年2月底，12:00-22:00', 330.00, '冬季限定，学生老人半价', '冰雪景观', '地铁2号线冰雪大世界站', '世界最大冰雪主题游乐园，冰雕、雪雕、冰雪城堡，夜景璀璨。【周边推荐美食】马迭尔冰棍、俄式红肠、羊肉火锅、东北炖菜。'),
('太阳岛', 'Taiyang Dao', '哈尔滨市松北区警备路3号', '松北区', '08:00-18:00（冬季缩短）', 30.00, '学生半价，冬季与冰雪大世界联动', '自然景区', '轮渡或地铁3号线', '松花江中的岛屿，夏季绿树成荫，冬季是雪博会场地。【周边推荐美食】江鱼、东北菜、俄式小吃。'),
('圣索菲亚大教堂', 'Sheng Suofeiya Dajiaotang', '哈尔滨市道里区透笼街88号', '道里区', '08:30-17:00（冬季16:30闭馆）', 20.00, '学生半价，内部有哈尔滨城市历史展', '宗教建筑', '地铁1号线哈东站转公交', '远东地区最大的东正教堂，拜占庭式建筑，洋葱头穹顶，是哈尔滨地标。【周边推荐美食】秋林里道斯红肠、俄式面包、罐焖牛肉。'),
('松花江', 'Songhua Jiang', '哈尔滨市道里区', '道里区', '全天开放，冬季可玩冰上项目', 0.00, '免费，冬季冰面活动丰富', '自然水域', '公交至防洪纪念塔站', '黑龙江最大支流，夏季可游船，冬季冰面成为天然游乐场。【周边推荐美食】防洪纪念塔附近俄式餐厅、东北炖菜、饺子。');