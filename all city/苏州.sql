-- 苏州景点信息总表
CREATE TABLE IF NOT EXISTS `suzhou_scenic_spots` (
    `id` INT UNSIGNED AUTO_INCREMENT COMMENT '自增主键ID（无业务意义）' ,
    `spot_name` VARCHAR(100) NOT NULL COMMENT '景点名称（唯一）',
    `pinyin_name` VARCHAR(200) DEFAULT '' COMMENT '景点拼音（方便检索）',
    `location` VARCHAR(200) NOT NULL COMMENT '详细地址（精确到街道/门牌号）',
    `district` VARCHAR(50) NOT NULL COMMENT '所属行政区（如东城区、海淀区）',
    `opening_hours` VARCHAR(300) NOT NULL COMMENT '开放时间（区分旺季/淡季/特殊闭馆）',
    `ticket_price` DECIMAL(10,2) DEFAULT 0.00 COMMENT '门票价格（元，0表示免费）',
    `ticket_note` VARCHAR(300) DEFAULT '' COMMENT '门票备注（如优惠政策、预约要求）',
    `category` VARCHAR(50) NOT NULL COMMENT '景点类别（皇家宫殿/长城/园林等）',
    `traffic` VARCHAR(500) DEFAULT '' COMMENT '交通方式（地铁/公交）',
    `description` TEXT COMMENT '景点简介（详细版）',
    `created_at` TIMESTAMP DEFAULT CURRENT_TIMESTAMP COMMENT '数据创建时间',
    `updated_at` TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '数据更新时间',
    PRIMARY KEY (`id`),
    UNIQUE KEY `uk_spot_name` (`spot_name`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='苏州核心景点信息总表（含详细字段）';

INSERT INTO `suzhou_scenic_spots`
(`spot_name`, `pinyin_name`, `location`, `district`, `opening_hours`, `ticket_price`, `ticket_note`, `category`, `traffic`, `description`)
VALUES
('拙政园', 'Zhuozheng Yuan', '苏州市姑苏区东北街178号', '姑苏区', '07:30-17:30', 70.00, '旺季上浮，学生半价', '古典园林', '地铁4号线北寺塔站', '中国四大名园之首，江南园林巅峰之作。【周边推荐美食】松鼠桂鱼、响油鳝糊、苏式汤面、桂花糕。'),
('狮子林', 'Shizi Lin', '苏州市姑苏区园林路23号', '姑苏区', '07:30-17:30', 40.00, '联票更划算', '古典园林', '地铁4号线北寺塔站', '以假山闻名，石头像狮子，趣味十足。【周边推荐美食】蟹黄汤包、赤豆小圆子、薄荷糕。'),
('平江路', 'Pingjiang Lu', '苏州市姑苏区平江路', '姑苏区', '全天开放', 0.00, '免费古街', '历史街区', '地铁1号线临顿路站', '苏州最有味道的老街，小桥流水，文艺小店超多。【周边推荐美食】鸡头米、梅花糕、海棠糕、苏式绿豆汤。'),
('寒山寺', 'Hanshan Si', '苏州市姑苏区寒山寺弄24号', '姑苏区', '07:30-17:00', 20.00, '香火另购', '古寺', '公交游3路寒山寺站', '夜半钟声到客船，唐诗名寺。【周边推荐美食】素面、苏式糕点。'),
('金鸡湖', 'Jinji Hu', '苏州市吴中区金鸡湖', '吴中区', '全天开放', 0.00, '免费，夜景超美', '现代湖景', '地铁1号线东方之门站', '苏州现代地标，东方之门、音乐喷泉。【周边推荐美食】湖景餐厅、苏帮菜、奶茶甜品。');