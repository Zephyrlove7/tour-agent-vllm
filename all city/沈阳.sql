-- 沈阳景点信息总表
CREATE TABLE IF NOT EXISTS `shenyang_scenic_spots` (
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
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='沈阳核心景点信息总表';

INSERT INTO `shenyang_scenic_spots`
(`spot_name`, `pinyin_name`, `location`, `district`, `opening_hours`, `ticket_price`, `ticket_note`, `category`, `traffic`, `description`)
VALUES
('沈阳故宫', 'Shenyang Gugong', '沈阳市沈河区沈阳路171号', '沈河区', '08:30-17:00（冬季16:30闭馆，周一闭馆）', 60.00, '学生老人半价，需预约', '皇家宫殿', '地铁1号线怀远门站', '关外唯一皇家宫殿，清早期建筑群，有大政殿、十王亭等。【周边推荐美食】老边饺子、马家烧麦、熏肉大饼、锅包肉。'),
('张氏帅府博物馆', 'Zhangshi Shuai Fu', '沈阳市沈河区朝阳街少帅府巷46号', '沈河区', '08:30-17:00（周一闭馆）', 46.00, '联票含赵一荻故居', '名人故居', '地铁1号线中街站', '张作霖、张学良府邸，中西合璧建筑，近代东北历史地标。【周边推荐美食】中街冰点城、杨家吊炉饼、豆腐脑。'),
('北陵公园（清昭陵）', 'Beiling Gongyuan', '沈阳市皇姑区泰山路12号', '皇姑区', '07:00-19:00（夏季）', 50.00, '公园免费，陵寝收费', '皇家陵园', '地铁2号线北陵公园站', '清太宗皇太极陵墓，清代关外三陵中规模最大的。【周边推荐美食】满族八大碗、东北炖菜、酸菜白肉锅。'),
('中街步行街', 'Zhongjie Buxingjie', '沈阳市沈河区中街路', '沈河区', '全天开放', 0.00, '免费', '商业街区', '地铁1号线中街站', '东北第一街，百年商业街，老字号云集。【周边推荐美食】老边饺子、李连贵熏肉大饼、炒焖子。'),
('九一八历史博物馆', 'Jiuyiba Lishi Bowuguan', '沈阳市大东区望花南街46号', '大东区', '09:00-17:00（周一闭馆）', 0.00, '凭身份证入馆', '历史博物馆', '地铁4号线文官屯站', '铭记九一八事变的专题馆，爱国主义教育基地。【周边推荐美食】东北菜、铁锅炖、冷面。');