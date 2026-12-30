CREATE DATABASE  IF NOT EXISTS `spadb` /*!40100 DEFAULT CHARACTER SET utf8mb4 COLLATE utf8mb4_0900_ai_ci */ /*!80016 DEFAULT ENCRYPTION='N' */;
USE `spadb`;
-- MySQL dump 10.13  Distrib 8.0.46, for Win64 (x86_64)
--
-- Host: localhost    Database: spadb
-- ------------------------------------------------------
-- Server version	8.0.46

/*!40101 SET @OLD_CHARACTER_SET_CLIENT=@@CHARACTER_SET_CLIENT */;
/*!40101 SET @OLD_CHARACTER_SET_RESULTS=@@CHARACTER_SET_RESULTS */;
/*!40101 SET @OLD_COLLATION_CONNECTION=@@COLLATION_CONNECTION */;
/*!50503 SET NAMES utf8 */;
/*!40103 SET @OLD_TIME_ZONE=@@TIME_ZONE */;
/*!40103 SET TIME_ZONE='+00:00' */;
/*!40014 SET @OLD_UNIQUE_CHECKS=@@UNIQUE_CHECKS, UNIQUE_CHECKS=0 */;
/*!40014 SET @OLD_FOREIGN_KEY_CHECKS=@@FOREIGN_KEY_CHECKS, FOREIGN_KEY_CHECKS=0 */;
/*!40101 SET @OLD_SQL_MODE=@@SQL_MODE, SQL_MODE='NO_AUTO_VALUE_ON_ZERO' */;
/*!40111 SET @OLD_SQL_NOTES=@@SQL_NOTES, SQL_NOTES=0 */;

--
-- Table structure for table `booking`
--

DROP TABLE IF EXISTS `booking`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `booking` (
  `booking_code` varchar(20) NOT NULL,
  `created_date` datetime DEFAULT NULL,
  `appointment_date` datetime NOT NULL,
  `end_date` datetime NOT NULL,
  `actual_start_time` datetime DEFAULT NULL,
  `guest_count` int DEFAULT NULL,
  `note` text,
  `cancel_reason` text,
  `no_service_selected` tinyint(1) DEFAULT NULL,
  `status` enum('PENDING','CONFIRMED','IN_PROGRESS','WAITING_PAYMENT','COMPLETED','CANCELLED') DEFAULT NULL,
  `customer_id` int NOT NULL,
  `technician_id` int DEFAULT NULL,
  `receptionist_id` int DEFAULT NULL,
  `branch_id` int NOT NULL,
  `id` int NOT NULL AUTO_INCREMENT,
  `discount_code` varchar(40) DEFAULT NULL,
  PRIMARY KEY (`id`),
  UNIQUE KEY `booking_code` (`booking_code`),
  KEY `customer_id` (`customer_id`),
  KEY `technician_id` (`technician_id`),
  KEY `receptionist_id` (`receptionist_id`),
  KEY `branch_id` (`branch_id`),
  CONSTRAINT `booking_ibfk_1` FOREIGN KEY (`customer_id`) REFERENCES `user` (`id`),
  CONSTRAINT `booking_ibfk_2` FOREIGN KEY (`technician_id`) REFERENCES `user` (`id`),
  CONSTRAINT `booking_ibfk_3` FOREIGN KEY (`receptionist_id`) REFERENCES `user` (`id`),
  CONSTRAINT `booking_ibfk_4` FOREIGN KEY (`branch_id`) REFERENCES `branch` (`id`)
) ENGINE=InnoDB AUTO_INCREMENT=7 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `booking`
--

LOCK TABLES `booking` WRITE;
/*!40000 ALTER TABLE `booking` DISABLE KEYS */;
INSERT INTO `booking` VALUES ('SPA260001','2026-12-25 21:25:07','2026-12-26 14:00:00','2026-12-26 15:00:00','2026-12-26 14:00:00',1,'Khách da nhạy cảm',NULL,0,'COMPLETED',9,4,2,1,1,NULL),('SPA261229F54B4','2026-12-29 19:54:16','2026-12-30 16:00:00','2026-12-30 17:00:00','2026-12-29 20:38:33',1,'',NULL,0,'COMPLETED',13,5,2,1,3,NULL),('SPA2612296E2C1','2026-12-29 20:57:51','2026-12-30 13:30:00','2026-12-30 14:30:00','2026-12-29 21:01:03',2,'',NULL,0,'COMPLETED',14,5,2,1,4,NULL),('SPA26122933A4B','2026-12-29 21:20:15','2026-12-30 13:30:00','2026-12-30 14:30:00','2026-12-29 21:25:47',1,'nam',NULL,1,'WAITING_PAYMENT',3,15,16,3,5,NULL),('SPA261229A5624','2026-12-29 22:18:00','2026-12-30 09:00:00','2026-12-30 10:00:00',NULL,1,'',NULL,0,'PENDING',13,NULL,NULL,1,6,NULL);
/*!40000 ALTER TABLE `booking` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `booking_detail`
--

DROP TABLE IF EXISTS `booking_detail`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `booking_detail` (
  `quantity` int DEFAULT NULL,
  `price` float DEFAULT NULL,
  `duration` int DEFAULT NULL,
  `is_done` tinyint(1) DEFAULT NULL,
  `booking_id` int NOT NULL,
  `service_id` int NOT NULL,
  `id` int NOT NULL AUTO_INCREMENT,
  PRIMARY KEY (`id`),
  KEY `booking_id` (`booking_id`),
  KEY `service_id` (`service_id`),
  CONSTRAINT `booking_detail_ibfk_1` FOREIGN KEY (`booking_id`) REFERENCES `booking` (`id`),
  CONSTRAINT `booking_detail_ibfk_2` FOREIGN KEY (`service_id`) REFERENCES `service` (`id`)
) ENGINE=InnoDB AUTO_INCREMENT=6 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `booking_detail`
--

LOCK TABLES `booking_detail` WRITE;
/*!40000 ALTER TABLE `booking_detail` DISABLE KEYS */;
INSERT INTO `booking_detail` VALUES (1,350000,60,1,1,1,1),(1,350000,60,0,3,1,3),(2,350000,60,0,4,1,4),(1,650000,60,0,6,2,5);
/*!40000 ALTER TABLE `booking_detail` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `branch`
--

DROP TABLE IF EXISTS `branch`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `branch` (
  `name` varchar(100) NOT NULL,
  `address` varchar(200) NOT NULL,
  `phone` varchar(20) DEFAULT NULL,
  `open_hour` int DEFAULT NULL,
  `close_hour` int DEFAULT NULL,
  `id` int NOT NULL AUTO_INCREMENT,
  PRIMARY KEY (`id`),
  UNIQUE KEY `name` (`name`)
) ENGINE=InnoDB AUTO_INCREMENT=4 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `branch`
--

LOCK TABLES `branch` WRITE;
/*!40000 ALTER TABLE `branch` DISABLE KEYS */;
INSERT INTO `branch` VALUES ('Chi nhánh Quận 1','123 Nguyễn Huệ, Q.1, TP.HCM','02838221111',9,21,1),('Chi nhánh Thủ Đức','45 Võ Văn Ngân, Thủ Đức, TP.HCM','02838992222',9,21,2),('Chi nhánh Bình Thạnh','94/14 Võ Oanh, P 25, Q Bình Thạnh','0814380832',9,21,3);
/*!40000 ALTER TABLE `branch` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `category`
--

DROP TABLE IF EXISTS `category`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `category` (
  `name` varchar(50) NOT NULL,
  `id` int NOT NULL AUTO_INCREMENT,
  PRIMARY KEY (`id`),
  UNIQUE KEY `name` (`name`)
) ENGINE=InnoDB AUTO_INCREMENT=6 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `category`
--

LOCK TABLES `category` WRITE;
/*!40000 ALTER TABLE `category` DISABLE KEYS */;
INSERT INTO `category` VALUES ('Chăm sóc cơ thể',4),('Chăm sóc da mặt',1),('Gội đầu dưỡng sinh',3),('Massage thư giãn',2),('Xông hơi thảo dược',5);
/*!40000 ALTER TABLE `category` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `notification`
--

DROP TABLE IF EXISTS `notification`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `notification` (
  `channel` varchar(20) DEFAULT NULL,
  `content` text NOT NULL,
  `is_read` tinyint(1) DEFAULT NULL,
  `created_date` datetime DEFAULT NULL,
  `user_id` int NOT NULL,
  `id` int NOT NULL AUTO_INCREMENT,
  PRIMARY KEY (`id`),
  KEY `user_id` (`user_id`),
  CONSTRAINT `notification_ibfk_1` FOREIGN KEY (`user_id`) REFERENCES `user` (`id`)
) ENGINE=InnoDB AUTO_INCREMENT=24 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `notification`
--

LOCK TABLES `notification` WRITE;
/*!40000 ALTER TABLE `notification` DISABLE KEYS */;
INSERT INTO `notification` VALUES ('Zalo','Lịch hẹn SPA260002 đang ở trạng thái Chờ xác nhận. Cảm ơn quý khách!',0,'2026-12-28 21:25:07',9,1),('Zalo','Lịch hẹn SPA260002 lúc 29/12/2026 10:00 đã ĐƯỢC XÁC NHẬN. KTV phụ trách: Lê Mai (KTV).',0,'2026-12-29 18:48:43',9,2),('Hệ thống','Bạn được phân công lịch hẹn SPA260002 (Nguyễn Minh Anh) lúc 29/12/2026 10:00.',0,'2026-12-29 18:48:43',4,3),('Zalo','Lịch hẹn SPA260002 đã bị hủy. Lý do: Khách không đến (No-show)',0,'2026-12-29 19:20:59',9,4),('Zalo','Đặt lịch thành công! Mã: SPA261229F54B4 | 30/12/2026 16:00 | 1 người | Chăm sóc da mặt cơ bản (x1) | Trạng thái: Chờ xác nhận.',1,'2026-12-29 19:54:16',13,5),('Hệ thống','Có lịch hẹn mới SPA261229F54B4 từ huy nguyen lúc 30/12 16:00.',0,'2026-12-29 19:54:16',2,6),('Zalo','Lịch hẹn SPA261229F54B4 lúc 30/12/2026 16:00 đã ĐƯỢC XÁC NHẬN. KTV phụ trách: Phạm Hoa (KTV).',1,'2026-12-29 20:38:24',13,7),('Hệ thống','Bạn được phân công lịch hẹn SPA261229F54B4 (huy nguyen) lúc 30/12/2026 16:00.',0,'2026-12-29 20:38:24',5,8),('Zalo','Cảm ơn quý khách đã thanh toán hóa đơn HD26122912331 (350,000 VNĐ - ZaloPay QR). Hẹn gặp lại!',1,'2026-12-29 20:49:52',13,9),('Zalo','Đặt lịch thành công! Mã: SPA2612296E2C1 | 30/12/2026 13:30 | 2 người | Chưa chọn dịch vụ (tư vấn tại spa) | Trạng thái: Chờ xác nhận.',0,'2026-12-29 20:57:51',14,10),('Hệ thống','Có lịch hẹn mới SPA2612296E2C1 từ thanh thanh lúc 30/12 13:30.',0,'2026-12-29 20:57:51',2,11),('Zalo','Lịch hẹn SPA2612296E2C1 lúc 30/12/2026 13:30 đã ĐƯỢC XÁC NHẬN. KTV phụ trách: Phạm Hoa (KTV).',0,'2026-12-29 21:00:58',14,12),('Hệ thống','Bạn được phân công lịch hẹn SPA2612296E2C1 (thanh thanh) lúc 30/12/2026 13:30.',0,'2026-12-29 21:00:58',5,13),('Hệ thống','Lịch hẹn SPA2612296E2C1 đã thực hiện xong, đang CHỜ THANH TOÁN.',0,'2026-12-29 21:03:31',2,14),('Zalo','Đặt lịch thành công! Mã: SPA26122933A4B | 30/12/2026 13:30 | 1 người | Chưa chọn dịch vụ (tư vấn tại spa) | Trạng thái: Chờ xác nhận.',0,'2026-12-29 21:20:15',3,15),('Zalo','Lịch hẹn SPA26122933A4B lúc 30/12/2026 13:30 đã ĐƯỢC XÁC NHẬN. KTV phụ trách: Khanh Huy.',0,'2026-12-29 21:24:58',3,16),('Hệ thống','Bạn được phân công lịch hẹn SPA26122933A4B (Trần Thảo (Lễ tân CN2)) lúc 30/12/2026 13:30.',0,'2026-12-29 21:24:58',15,17),('Hệ thống','Lịch hẹn SPA26122933A4B đã thực hiện xong, đang CHỜ THANH TOÁN.',0,'2026-12-29 21:25:58',16,18),('Zalo','Cảm ơn quý khách đã thanh toán hóa đơn HD261229D4A95 (700,000 VNĐ - ZaloPay QR). Hẹn gặp lại!',0,'2026-12-29 21:48:54',14,19),('Zalo','Đặt lịch thành công! Mã: SPA261229A5624 | 31/12/2026 16:30 | 1 người | Liệu trình cấp ẩm HA (x1) | Trạng thái: Chờ xác nhận.',0,'2026-12-29 22:18:00',13,20),('Hệ thống','Có lịch hẹn mới SPA261229A5624 từ huy nguyen lúc 31/12 16:30.',0,'2026-12-29 22:18:00',2,21),('Zalo','Yêu cầu đổi lịch SPA261229A5624 sang 30/12/2026 09:00 đã được gửi, đang chờ lễ tân xác nhận lại.',0,'2026-12-29 22:18:31',13,22),('Hệ thống','Khách hàng đổi lịch SPA261229A5624 sang 30/12 09:00, vui lòng xác nhận lại.',0,'2026-12-29 22:18:31',2,23);
/*!40000 ALTER TABLE `notification` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `receipt`
--

DROP TABLE IF EXISTS `receipt`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `receipt` (
  `invoice_code` varchar(20) NOT NULL,
  `created_date` datetime DEFAULT NULL,
  `total_amount` float DEFAULT NULL,
  `payment_method` enum('CASH','ZALOPAY_QR','TRANSFER') DEFAULT NULL,
  `is_paid` tinyint(1) DEFAULT NULL,
  `booking_id` int DEFAULT NULL,
  `customer_id` int NOT NULL,
  `staff_id` int NOT NULL,
  `id` int NOT NULL AUTO_INCREMENT,
  `subtotal` float DEFAULT '0',
  `discount_percent` float DEFAULT '0',
  `discount_amount` float DEFAULT '0',
  `vat_rate` float DEFAULT '10',
  `vat_amount` float DEFAULT '0',
  `discount_code` varchar(40) DEFAULT NULL,
  PRIMARY KEY (`id`),
  UNIQUE KEY `invoice_code` (`invoice_code`),
  KEY `booking_id` (`booking_id`),
  KEY `customer_id` (`customer_id`),
  KEY `staff_id` (`staff_id`),
  CONSTRAINT `receipt_ibfk_1` FOREIGN KEY (`booking_id`) REFERENCES `booking` (`id`),
  CONSTRAINT `receipt_ibfk_2` FOREIGN KEY (`customer_id`) REFERENCES `user` (`id`),
  CONSTRAINT `receipt_ibfk_3` FOREIGN KEY (`staff_id`) REFERENCES `user` (`id`)
) ENGINE=InnoDB AUTO_INCREMENT=4 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `receipt`
--

LOCK TABLES `receipt` WRITE;
/*!40000 ALTER TABLE `receipt` DISABLE KEYS */;
INSERT INTO `receipt` VALUES ('HD260001','2026-12-26 15:00:00',350000,'ZALOPAY_QR',1,1,9,2,1,0,0,0,10,0,NULL),('HD26122912331','2026-12-29 20:49:52',350000,'CASH',1,3,13,2,2,0,0,0,10,0,NULL),('HD261229D4A95','2026-12-29 21:48:54',700000,'ZALOPAY_QR',1,4,14,1,3,0,0,0,10,0,NULL);
/*!40000 ALTER TABLE `receipt` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `receipt_details`
--

DROP TABLE IF EXISTS `receipt_details`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `receipt_details` (
  `quantity` int DEFAULT NULL,
  `price` float DEFAULT NULL,
  `receipt_id` int NOT NULL,
  `service_id` int NOT NULL,
  `id` int NOT NULL AUTO_INCREMENT,
  PRIMARY KEY (`id`),
  KEY `receipt_id` (`receipt_id`),
  KEY `service_id` (`service_id`),
  CONSTRAINT `receipt_details_ibfk_1` FOREIGN KEY (`receipt_id`) REFERENCES `receipt` (`id`),
  CONSTRAINT `receipt_details_ibfk_2` FOREIGN KEY (`service_id`) REFERENCES `service` (`id`)
) ENGINE=InnoDB AUTO_INCREMENT=4 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `receipt_details`
--

LOCK TABLES `receipt_details` WRITE;
/*!40000 ALTER TABLE `receipt_details` DISABLE KEYS */;
INSERT INTO `receipt_details` VALUES (1,350000,1,1,1),(1,350000,2,1,2),(2,350000,3,1,3);
/*!40000 ALTER TABLE `receipt_details` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `review`
--

DROP TABLE IF EXISTS `review`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `review` (
  `rating` int NOT NULL,
  `comment` text,
  `created_date` datetime DEFAULT NULL,
  `customer_id` int NOT NULL,
  `service_id` int NOT NULL,
  `id` int NOT NULL AUTO_INCREMENT,
  PRIMARY KEY (`id`),
  KEY `customer_id` (`customer_id`),
  KEY `service_id` (`service_id`),
  CONSTRAINT `review_ibfk_1` FOREIGN KEY (`customer_id`) REFERENCES `user` (`id`),
  CONSTRAINT `review_ibfk_2` FOREIGN KEY (`service_id`) REFERENCES `service` (`id`)
) ENGINE=InnoDB AUTO_INCREMENT=2 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `review`
--

LOCK TABLES `review` WRITE;
/*!40000 ALTER TABLE `review` DISABLE KEYS */;
INSERT INTO `review` VALUES (5,'Nhân viên nhiệt tình, da mịn rõ rệt!','2026-12-28 21:25:07',9,1,1);
/*!40000 ALTER TABLE `review` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `service`
--

DROP TABLE IF EXISTS `service`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `service` (
  `name` varchar(100) NOT NULL,
  `description` text,
  `image` varchar(255) DEFAULT NULL,
  `active` tinyint(1) DEFAULT NULL,
  `price` float DEFAULT NULL,
  `duration` int DEFAULT NULL,
  `category_id` int NOT NULL,
  `created_by_id` int DEFAULT NULL,
  `id` int NOT NULL AUTO_INCREMENT,
  PRIMARY KEY (`id`),
  KEY `category_id` (`category_id`),
  KEY `created_by_id` (`created_by_id`),
  CONSTRAINT `service_ibfk_1` FOREIGN KEY (`category_id`) REFERENCES `category` (`id`),
  CONSTRAINT `service_ibfk_2` FOREIGN KEY (`created_by_id`) REFERENCES `user` (`id`)
) ENGINE=InnoDB AUTO_INCREMENT=10 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `service`
--

LOCK TABLES `service` WRITE;
/*!40000 ALTER TABLE `service` DISABLE KEYS */;
INSERT INTO `service` VALUES ('Chăm sóc da mặt cơ bản','Làm sạch sâu, xông hơi, hút mụn và đắp mặt nạ cấp ẩm.','/static/images/chamsocdamatcoban.jpg',1,350000,60,1,1,1),('Liệu trình cấp ẩm HA','Điện di tinh chất Hyaluronic Acid giúp da căng bóng.','/static/images/lieutrinhcapamha.png',1,650000,60,1,1,2),('Lấy nhân mụn chuẩn y khoa','Sát khuẩn, lấy nhân mụn kết hợp ánh sáng sinh học.','/static/images/nhamun.jpg',1,450000,90,1,1,3),('Massage body đá nóng','Thư giãn cơ bắp với đá bazan nóng tự nhiên.','/static/images/masabody.jpg',1,500000,90,2,1,4),('Massage cổ vai gáy','Giảm đau nhức vùng vai gáy, phù hợp dân văn phòng.','/static/images/masacovai.jpg',1,300000,60,2,1,5),('Massage tinh dầu thảo mộc','Ấn huyệt nhẹ nhàng kết hợp tinh dầu oải hương.','/static/images/masatinhdau.jpg',1,480000,60,2,1,6),('Gội đầu dưỡng sinh Trung Hoa','Gội thảo dược, massage đầu vai gáy, đắp mắt ấm.','/static/images/goidau.jpg',1,250000,60,3,1,7),('Tẩy tế bào chết toàn thân','Cà phê nguyên chất và dầu dừa giúp sáng mịn da.','/static/images/taytebaochet.jpg',1,400000,60,4,1,8),('Ủ trắng phi thuyền collagen','Nuôi dưỡng làn da đều màu và bổ sung độ ẩm.','/static/images/utrang.jpg',1,850000,90,4,1,9);
/*!40000 ALTER TABLE `service` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `spa_setting`
--

DROP TABLE IF EXISTS `spa_setting`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `spa_setting` (
  `vat_rate` float NOT NULL,
  `max_guests_per_technician_day` int NOT NULL,
  `max_discount_percent` float NOT NULL,
  `promotion_code` varchar(40) NOT NULL,
  `promotion_percent` float NOT NULL,
  `id` int NOT NULL AUTO_INCREMENT,
  PRIMARY KEY (`id`)
) ENGINE=InnoDB AUTO_INCREMENT=2 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `spa_setting`
--

LOCK TABLES `spa_setting` WRITE;
/*!40000 ALTER TABLE `spa_setting` DISABLE KEYS */;
INSERT INTO `spa_setting` VALUES (10,5,20,'SERENITY20',20,1);
/*!40000 ALTER TABLE `spa_setting` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `treatment_detail`
--

DROP TABLE IF EXISTS `treatment_detail`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `treatment_detail` (
  `performed_date` datetime DEFAULT NULL,
  `customer_condition` text,
  `result` text,
  `products_used` varchar(255) DEFAULT NULL,
  `note` text,
  `plan_id` int NOT NULL,
  `booking_id` int DEFAULT NULL,
  `id` int NOT NULL AUTO_INCREMENT,
  PRIMARY KEY (`id`),
  KEY `plan_id` (`plan_id`),
  KEY `booking_id` (`booking_id`),
  CONSTRAINT `treatment_detail_ibfk_1` FOREIGN KEY (`plan_id`) REFERENCES `treatment_plan` (`id`),
  CONSTRAINT `treatment_detail_ibfk_2` FOREIGN KEY (`booking_id`) REFERENCES `booking` (`id`)
) ENGINE=InnoDB AUTO_INCREMENT=2 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `treatment_detail`
--

LOCK TABLES `treatment_detail` WRITE;
/*!40000 ALTER TABLE `treatment_detail` DISABLE KEYS */;
INSERT INTO `treatment_detail` VALUES ('2026-12-26 14:00:00','Da khô nhẹ vùng má','Da dịu, đủ ẩm sau buổi 1','Sữa rửa mặt dịu nhẹ, Mặt nạ HA',NULL,1,1,1);
/*!40000 ALTER TABLE `treatment_detail` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `treatment_plan`
--

DROP TABLE IF EXISTS `treatment_plan`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `treatment_plan` (
  `created_date` datetime DEFAULT NULL,
  `total_sessions` int DEFAULT NULL,
  `note` text,
  `customer_id` int NOT NULL,
  `technician_id` int DEFAULT NULL,
  `service_id` int NOT NULL,
  `id` int NOT NULL AUTO_INCREMENT,
  PRIMARY KEY (`id`),
  KEY `customer_id` (`customer_id`),
  KEY `technician_id` (`technician_id`),
  KEY `service_id` (`service_id`),
  CONSTRAINT `treatment_plan_ibfk_1` FOREIGN KEY (`customer_id`) REFERENCES `user` (`id`),
  CONSTRAINT `treatment_plan_ibfk_2` FOREIGN KEY (`technician_id`) REFERENCES `user` (`id`),
  CONSTRAINT `treatment_plan_ibfk_3` FOREIGN KEY (`service_id`) REFERENCES `service` (`id`)
) ENGINE=InnoDB AUTO_INCREMENT=4 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `treatment_plan`
--

LOCK TABLES `treatment_plan` WRITE;
/*!40000 ALTER TABLE `treatment_plan` DISABLE KEYS */;
INSERT INTO `treatment_plan` VALUES ('2026-12-28 21:25:07',5,'Liệu trình phục hồi ẩm',9,4,1,1),('2026-12-29 19:19:00',2,'',1,2,9,2),('2026-12-29 21:49:01',1,'',1,2,1,3);
/*!40000 ALTER TABLE `treatment_plan` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `user`
--

DROP TABLE IF EXISTS `user`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `user` (
  `name` varchar(50) NOT NULL,
  `username` varchar(50) NOT NULL,
  `password` varchar(100) NOT NULL,
  `phone` varchar(20) DEFAULT NULL,
  `email` varchar(100) DEFAULT NULL,
  `avatar` varchar(255) DEFAULT NULL,
  `user_role` enum('ADMIN','RECEPTIONIST','TECHNICIAN','CUSTOMER') DEFAULT NULL,
  `specialty` varchar(100) DEFAULT NULL,
  `active` tinyint(1) DEFAULT NULL,
  `no_show_count` int DEFAULT NULL,
  `branch_id` int DEFAULT NULL,
  `id` int NOT NULL AUTO_INCREMENT,
  PRIMARY KEY (`id`),
  UNIQUE KEY `username` (`username`),
  KEY `branch_id` (`branch_id`),
  CONSTRAINT `user_ibfk_1` FOREIGN KEY (`branch_id`) REFERENCES `branch` (`id`)
) ENGINE=InnoDB AUTO_INCREMENT=17 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `user`
--

LOCK TABLES `user` WRITE;
/*!40000 ALTER TABLE `user` DISABLE KEYS */;
INSERT INTO `user` VALUES ('Quản lý Spa','admin','e10adc3949ba59abbe56e057f20f883e','0901000001','admin@spa.vn','https://res.cloudinary.com/dxxwcby8l/image/upload/v1647056401/ipmsmnxjydrhpo21xrd8.jpg','ADMIN',NULL,1,0,1,1),('Nguyễn Lan (Lễ tân)','letan1','e10adc3949ba59abbe56e057f20f883e','0901000002','letan1@spa.vn','https://res.cloudinary.com/dxxwcby8l/image/upload/v1647056401/ipmsmnxjydrhpo21xrd8.jpg','RECEPTIONIST',NULL,1,0,1,2),('Trần Thảo (Lễ tân CN2)','letan2','e10adc3949ba59abbe56e057f20f883e','0901000003','letan2@spa.vn','https://res.cloudinary.com/dxxwcby8l/image/upload/v1647056401/ipmsmnxjydrhpo21xrd8.jpg','RECEPTIONIST',NULL,1,0,2,3),('Lê Mai (KTV)','ktv1','e10adc3949ba59abbe56e057f20f883e','0901000011',NULL,'https://res.cloudinary.com/dxxwcby8l/image/upload/v1647056401/ipmsmnxjydrhpo21xrd8.jpg','TECHNICIAN','Chăm sóc da mặt',1,0,1,4),('Phạm Hoa (KTV)','ktv2','e10adc3949ba59abbe56e057f20f883e','0901000012',NULL,'https://res.cloudinary.com/dxxwcby8l/image/upload/v1647056401/ipmsmnxjydrhpo21xrd8.jpg','TECHNICIAN','Massage thư giãn',1,0,1,5),('Võ Linh (KTV)','ktv3','e10adc3949ba59abbe56e057f20f883e','0901000013',NULL,'https://res.cloudinary.com/dxxwcby8l/image/upload/v1647056401/ipmsmnxjydrhpo21xrd8.jpg','TECHNICIAN','Gội đầu dưỡng sinh',1,0,1,6),('Đặng Vy (KTV CN2)','ktv4','e10adc3949ba59abbe56e057f20f883e','0901000014',NULL,'https://res.cloudinary.com/dxxwcby8l/image/upload/v1647056401/ipmsmnxjydrhpo21xrd8.jpg','TECHNICIAN','Chăm sóc da & Body',1,0,2,7),('Hoàng Ngọc (KTV CN2)','ktv5','e10adc3949ba59abbe56e057f20f883e','0901000015',NULL,'https://res.cloudinary.com/dxxwcby8l/image/upload/v1647056401/ipmsmnxjydrhpo21xrd8.jpg','TECHNICIAN','Massage thảo mộc',1,0,2,8),('Nguyễn Minh Anh','khach1','e10adc3949ba59abbe56e057f20f883e','0912345678','minhanh@gmail.com','https://res.cloudinary.com/dxxwcby8l/image/upload/v1647056401/ipmsmnxjydrhpo21xrd8.jpg','CUSTOMER',NULL,0,1,NULL,9),('huy nguyen','huy nguyen','202cb962ac59075b964b07152d234b70','0814380832','nguyendoanthanhhuy121@gmail.com','/static/uploads/8cc850df529d406495adaf6c0b5f0700.jpg','CUSTOMER',NULL,1,0,NULL,13),('thanh thanh','thanh','c20ad4d76fe97759aa27a0c99bff6710','0814380832','nguyendoanthanhhuy121@gmail.com','https://res.cloudinary.com/dxxwcby8l/image/upload/v1647056401/ipmsmnxjydrhpo21xrd8.jpg','CUSTOMER',NULL,1,0,NULL,14),('Khanh Huy','ktv6','e10adc3949ba59abbe56e057f20f883e','09100000666','khanhhuy@spa','https://res.cloudinary.com/dxxwcby8l/image/upload/v1647056401/ipmsmnxjydrhpo21xrd8.jpg','TECHNICIAN','Nam massage',1,0,3,15),('Thanh Nguyen','letan3','e10adc3949ba59abbe56e057f20f883e','09100000006','thanhnguyen@spa','https://res.cloudinary.com/dxxwcby8l/image/upload/v1647056401/ipmsmnxjydrhpo21xrd8.jpg','RECEPTIONIST',NULL,1,0,3,16);
/*!40000 ALTER TABLE `user` ENABLE KEYS */;
UNLOCK TABLES;
/*!40103 SET TIME_ZONE=@OLD_TIME_ZONE */;

/*!40101 SET SQL_MODE=@OLD_SQL_MODE */;
/*!40014 SET FOREIGN_KEY_CHECKS=@OLD_FOREIGN_KEY_CHECKS */;
/*!40014 SET UNIQUE_CHECKS=@OLD_UNIQUE_CHECKS */;
/*!40101 SET CHARACTER_SET_CLIENT=@OLD_CHARACTER_SET_CLIENT */;
/*!40101 SET CHARACTER_SET_RESULTS=@OLD_CHARACTER_SET_RESULTS */;
/*!40101 SET COLLATION_CONNECTION=@OLD_COLLATION_CONNECTION */;
/*!40111 SET SQL_NOTES=@OLD_SQL_NOTES */;

-- Dump completed on 2026-12-30 11:22:17
