#!/usr/bin/env python3
import rclpy
from rclpy.node import Node
from rclpy.executors import MultiThreadedExecutor
from geometry_msgs.msg import PointStamped, PoseStamped
from nav2_simple_commander.robot_navigator import BasicNavigator, TaskResult
import threading
import time

# --- 1. Sadece Dinleme Yapan Node (Arka Planda Çalışacak) ---
class CleaningListener(Node):
    def __init__(self):
        super().__init__('cleaning_listener')
        
        self.subscription = self.create_subscription(
            PointStamped,
            '/clicked_point',
            self.rviz_callback,
            10)
        
        # Durum Bayrakları
        self.start_requested = False
        self.stop_requested = False
        self.is_running = False 

        self.get_logger().info('🤖 TEMİZLİK ROBOTU HAZIR!')
        self.get_logger().info('🖱️  RViz "Publish Point" Tuşu:')
        self.get_logger().info('    1. Tık -> TEMİZLİĞİ BAŞLATIR')
        self.get_logger().info('    2. Tık -> DURDURUR VE EVE (DOCK) DÖNER')

    def rviz_callback(self, msg):
        if not self.is_running:
            # Eğer robot boştaysa -> BAŞLAT
            self.get_logger().info('🚀 [RViz] BAŞLAT KOMUTU ALINDI!')
            self.start_requested = True
            self.stop_requested = False
            self.is_running = True
        else:
            # Eğer robot çalışıyorsa -> DURDUR
            self.get_logger().warn('🛑 [RViz] DURDUR KOMUTU ALINDI!')
            self.stop_requested = True
            self.start_requested = False

# --- 2. Yardımcı Fonksiyonlar ---
def create_pose(navigator, x, y):
    pose = PoseStamped()
    pose.header.frame_id = 'map'
    # Zaman damgasını O AN alıyoruz
    pose.header.stamp = navigator.get_clock().now().to_msg()
    pose.pose.position.x = float(x)
    pose.pose.position.y = float(y)
    pose.pose.orientation.w = 1.0
    return pose

def generate_coverage_path(navigator):
    # 2+1 Ev Zikzak Rotası
    waypoints = []
    # Salon (Sol taraf)
    waypoints.append(create_pose(navigator, -2.0, 3.0))
    waypoints.append(create_pose(navigator, -4.0, 3.0))
    waypoints.append(create_pose(navigator, -4.0, 1.0))
    waypoints.append(create_pose(navigator, -2.0, 1.0))
    waypoints.append(create_pose(navigator, -2.0, -1.0))
    waypoints.append(create_pose(navigator, -4.0, -1.0))
    waypoints.append(create_pose(navigator, -4.0, -3.0))
    waypoints.append(create_pose(navigator, -2.0, -3.0))
    # Koridor
    waypoints.append(create_pose(navigator, 0.0, 0.0))
    # Yatak Odası 1 (Sağ Üst)
    waypoints.append(create_pose(navigator, 2.0, 1.5))
    waypoints.append(create_pose(navigator, 4.0, 1.5))
    waypoints.append(create_pose(navigator, 4.0, 3.5))
    waypoints.append(create_pose(navigator, 2.0, 3.5))
    # Yatak Odası 2 (Sağ Alt)
    waypoints.append(create_pose(navigator, 2.0, -1.5))
    waypoints.append(create_pose(navigator, 4.0, -1.5))
    waypoints.append(create_pose(navigator, 4.0, -3.5))
    waypoints.append(create_pose(navigator, 2.0, -3.5))
    return waypoints

# --- 3. Ana Akış (Main Thread) ---
def main():
    rclpy.init()
    
    # Listener Node'u Arka Planda Başlat
    listener = CleaningListener()
    executor = MultiThreadedExecutor()
    executor.add_node(listener)
    spin_thread = threading.Thread(target=executor.spin, daemon=True)
    spin_thread.start()

    # Navigator'ı Ana Thread'de Başlat
    navigator = BasicNavigator()

    # --- ANA DÖNGÜ ---
    try:
        while rclpy.ok():
            # 1. Başlatma İsteği Var mı?
            if listener.start_requested:
                listener.start_requested = False 
                
                # Rotayı oluştur ve gönder
                path = generate_coverage_path(navigator)
                navigator.waitUntilNav2Active()
                navigator.followWaypoints(path)
                
                print("🧹 Temizlik başladı...")

                # 2. Görev Takibi ve İptal Kontrolü
                while not navigator.isTaskComplete():
                    # İptal istendi mi?
                    if listener.stop_requested:
                        print("⚠️ İptal ediliyor... Nav2 Durduruluyor...")
                        navigator.cancelTask()
                        # ÖNEMLİ: İptalin işlenmesi için azıcık bekle
                        time.sleep(1.0)
                        break 
                    
                    time.sleep(0.5)

                # 3. Sonuç İşleme ve Eve Dönüş
                result = navigator.getResult()
                if result == TaskResult.SUCCEEDED:
                    print("✅ Temizlik Bitti! Eve dönülüyor.")
                elif result == TaskResult.CANCELED or listener.stop_requested:
                    print("🏠 Eve dönülüyor (Görev İptal)...")
                
                # --- EVE DÖNÜŞ KISMI ---
                print("📍 Eve dönüş rotası hesaplanıyor...")
                # DÜZELTME: Dock pozisyonunu ŞİMDİKİ zamanla oluşturuyoruz
                # Eski timestamp kullanılırsa Nav2 reddeder!
                dock_pose = create_pose(navigator, 0.0, 0.0)
                
                navigator.goToPose(dock_pose)
                
                # Eve gidene kadar bekle
                while not navigator.isTaskComplete():
                    # Eve dönerken de iptal etmek istersen buraya ekleme yapılabilir
                    # Ama şimdilik eve dönmesini garanti edelim
                    pass 
                
                print("🏁 Robot Yuvada.")
                listener.is_running = False 
                listener.stop_requested = False

            time.sleep(0.1) 

    except KeyboardInterrupt:
        pass
    finally:
        navigator.lifecycleShutdown()
        rclpy.shutdown()

if __name__ == '__main__':
    main()
