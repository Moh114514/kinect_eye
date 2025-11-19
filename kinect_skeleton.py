from pykinect2 import PyKinectV2
from pykinect2 import PyKinectRuntime
import numpy as np
import cv2
import ctypes
import _ctypes

# --- 1. 初始化 Kinect ---
print("正在初始化 Kinect...")
print(f"请求的帧类型: Color={PyKinectV2.FrameSourceTypes_Color}, Body={PyKinectV2.FrameSourceTypes_Body}")

# 同时请求 彩色图像(Color) 和 骨骼数据(Body)
try:
    kinect = PyKinectRuntime.PyKinectRuntime(PyKinectV2.FrameSourceTypes_Color | PyKinectV2.FrameSourceTypes_Body)
    print("✓ Kinect 初始化成功")
    
    # 检查 Body Frame Reader 是否存在
    print(f"Body Frame Reader: {kinect._body_frame_reader}")
    print(f"Color Frame Reader: {kinect._color_frame_reader}")
    
    # 检查 Kinect 传感器状态
    if hasattr(kinect, '_kinect'):
        print(f"Kinect 传感器对象: {kinect._kinect}")
        if hasattr(kinect._kinect, 'IsAvailable'):
            print(f"Kinect 可用性: {kinect._kinect.IsAvailable}")
    
except Exception as e:
    print(f"✗ Kinect 初始化失败: {e}")
    import traceback
    traceback.print_exc()
    exit(1)

# 定义骨骼连接关系 (用于画线)
BONES = [
    # 躯干
    (PyKinectV2.JointType_Head, PyKinectV2.JointType_Neck),
    (PyKinectV2.JointType_Neck, PyKinectV2.JointType_SpineShoulder),
    (PyKinectV2.JointType_SpineShoulder, PyKinectV2.JointType_SpineMid),
    (PyKinectV2.JointType_SpineMid, PyKinectV2.JointType_SpineBase),
    
    # 右臂
    (PyKinectV2.JointType_SpineShoulder, PyKinectV2.JointType_ShoulderRight),
    (PyKinectV2.JointType_ShoulderRight, PyKinectV2.JointType_ElbowRight),
    (PyKinectV2.JointType_ElbowRight, PyKinectV2.JointType_WristRight),
    (PyKinectV2.JointType_WristRight, PyKinectV2.JointType_HandRight),
    (PyKinectV2.JointType_HandRight, PyKinectV2.JointType_HandTipRight),
    (PyKinectV2.JointType_WristRight, PyKinectV2.JointType_ThumbRight),
    
    # 左臂
    (PyKinectV2.JointType_SpineShoulder, PyKinectV2.JointType_ShoulderLeft),
    (PyKinectV2.JointType_ShoulderLeft, PyKinectV2.JointType_ElbowLeft),
    (PyKinectV2.JointType_ElbowLeft, PyKinectV2.JointType_WristLeft),
    (PyKinectV2.JointType_WristLeft, PyKinectV2.JointType_HandLeft),
    (PyKinectV2.JointType_HandLeft, PyKinectV2.JointType_HandTipLeft),
    (PyKinectV2.JointType_WristLeft, PyKinectV2.JointType_ThumbLeft),
    
    # 右腿
    (PyKinectV2.JointType_SpineBase, PyKinectV2.JointType_HipRight),
    (PyKinectV2.JointType_HipRight, PyKinectV2.JointType_KneeRight),
    (PyKinectV2.JointType_KneeRight, PyKinectV2.JointType_AnkleRight),
    (PyKinectV2.JointType_AnkleRight, PyKinectV2.JointType_FootRight),
    
    # 左腿
    (PyKinectV2.JointType_SpineBase, PyKinectV2.JointType_HipLeft),
    (PyKinectV2.JointType_HipLeft, PyKinectV2.JointType_KneeLeft),
    (PyKinectV2.JointType_KneeLeft, PyKinectV2.JointType_AnkleLeft),
    (PyKinectV2.JointType_AnkleLeft, PyKinectV2.JointType_FootLeft),
]

# 为不同的人分配不同的颜色 (BGR格式)
BODY_COLORS = [
    (0, 255, 0),      # 绿色 - 第1个人
    (255, 0, 0),      # 蓝色 - 第2个人
    (0, 255, 255),    # 黄色 - 第3个人
    (255, 0, 255),    # 粉色 - 第4个人
    (255, 165, 0),    # 橙色 - 第5个人
    (128, 0, 128),    # 紫色 - 第6个人
]

def draw_body_on_image(body, image, body_index=0, scale=0.5):
    """
    核心函数:将骨骼点画在彩色图片上
    :param scale: 图像缩放比例 (默认0.5即960x540)
    """
    joints = body.joints
    
    # 将所有关节点映射到彩色图像坐标系
    try:
        joint_points = kinect.body_joints_to_color_space(joints)
    except Exception as e:
        return
    
    # 为这个人选择颜色
    body_color = BODY_COLORS[body_index % len(BODY_COLORS)]
    
    # 遍历所有的骨骼连接
    for start_joint_type, end_joint_type in BONES:
        joint_start = joints[start_joint_type]
        joint_end = joints[end_joint_type]

        # 降低识别门槛:允许 Tracked 或 Inferred(推断) 状态的关节
        if (joint_start.TrackingState != PyKinectV2.TrackingState_NotTracked and 
            joint_end.TrackingState != PyKinectV2.TrackingState_NotTracked):
            
            # 获取映射后的2D坐标
            point_start = joint_points[start_joint_type]
            point_end = joint_points[end_joint_type]

            # 转换为整数像素坐标并应用缩放
            x1, y1 = int(point_start.x * scale), int(point_start.y * scale)
            x2, y2 = int(point_end.x * scale), int(point_end.y * scale)

            # 防止坐标超出图片范围
            h, w = image.shape[:2]
            if 0 <= x1 < w and 0 <= y1 < h and 0 <= x2 < w and 0 <= y2 < h:
                # Inferred状态用虚线表示,Tracked用实线
                if (joint_start.TrackingState == PyKinectV2.TrackingState_Inferred or
                    joint_end.TrackingState == PyKinectV2.TrackingState_Inferred):
                    # 虚线效果:线宽2,半透明
                    cv2.line(image, (x1, y1), (x2, y2), body_color, 2)
                else:
                    # 实线:线宽4
                    cv2.line(image, (x1, y1), (x2, y2), body_color, 4)
    
    # 绘制所有关节点
    for joint_type in range(PyKinectV2.JointType_Count):
        joint = joints[joint_type]
        if joint.TrackingState != PyKinectV2.TrackingState_NotTracked:
            point = joint_points[joint_type]
            x, y = int(point.x * scale), int(point.y * scale)
            h, w = image.shape[:2]
            if 0 <= x < w and 0 <= y < h:
                # Tracked状态:实心圆,Inferred状态:空心圆
                if joint.TrackingState == PyKinectV2.TrackingState_Tracked:
                    cv2.circle(image, (x, y), 8, body_color, -1)  # 实心
                else:
                    cv2.circle(image, (x, y), 8, body_color, 2)   # 空心
    
    # 在头部上方显示人体ID
    head_joint = joints[PyKinectV2.JointType_Head]
    if head_joint.TrackingState != PyKinectV2.TrackingState_NotTracked:
        head_point = joint_points[PyKinectV2.JointType_Head]
        head_x, head_y = int(head_point.x * scale), int(head_point.y * scale)
        h, w = image.shape[:2]
        if 0 <= head_x < w and 0 <= head_y < h:
            cv2.putText(image, f"Person {body_index + 1}", 
                       (head_x - 40, head_y - 20), 
                       cv2.FONT_HERSHEY_SIMPLEX, 0.6, body_color, 2)
    
    # 绘制手部状态
    try:
        draw_hand_state(body, image, joint_points, body_index, scale)
    except Exception as e:
        pass

def draw_hand_state(body, image, joint_points, body_index=0, scale=0.5):
    """
    绘制手部状态（开、闭、套索）
    """
    h, w = image.shape[:2]
    body_color = BODY_COLORS[body_index % len(BODY_COLORS)]
    
    # 右手状态
    right_hand_joint = body.joints[PyKinectV2.JointType_HandRight]
    if right_hand_joint.TrackingState != PyKinectV2.TrackingState_NotTracked:
        point = joint_points[PyKinectV2.JointType_HandRight]
        x, y = int(point.x * scale), int(point.y * scale)
        if 0 <= x < w and 0 <= y < h:
            if body.hand_right_state == PyKinectV2.HandState_Closed:
                cv2.circle(image, (x, y), 25, (0, 0, 255), 4)  # 红色圆圈 - 握拳
            elif body.hand_right_state == PyKinectV2.HandState_Open:
                cv2.circle(image, (x, y), 25, (0, 255, 0), 4)  # 绿色圆圈 - 张开
            elif body.hand_right_state == PyKinectV2.HandState_Lasso:
                cv2.circle(image, (x, y), 25, (255, 0, 0), 4)  # 蓝色圆圈 - 套索
    
    # 左手状态
    left_hand_joint = body.joints[PyKinectV2.JointType_HandLeft]
    if left_hand_joint.TrackingState != PyKinectV2.TrackingState_NotTracked:
        point = joint_points[PyKinectV2.JointType_HandLeft]
        x, y = int(point.x * scale), int(point.y * scale)
        if 0 <= x < w and 0 <= y < h:
            if body.hand_left_state == PyKinectV2.HandState_Closed:
                cv2.circle(image, (x, y), 25, (0, 0, 255), 4)  # 红色圆圈 - 握拳
            elif body.hand_left_state == PyKinectV2.HandState_Open:
                cv2.circle(image, (x, y), 25, (0, 255, 0), 4)  # 绿色圆圈 - 张开
            elif body.hand_left_state == PyKinectV2.HandState_Lasso:
                cv2.circle(image, (x, y), 25, (255, 0, 0), 4)  # 蓝色圆圈 - 套索

# --- 诊断 Body Frame Reader ---
print("\n" + "=" * 50)
print("Body Frame Reader 诊断")
print("=" * 50)

if kinect._body_frame_reader is None:
    print("✗ 严重错误：Body Frame Reader 未初始化!")
    print("  这意味着 Kinect 无法读取骨骼数据")
    print("  可能的原因:")
    print("  1. Kinect SDK 2.0 未正确安装")
    print("  2. Kinect 设备未连接或未识别")
    print("  3. USB 3.0 接口问题")
    print("\n请检查:")
    print("  - 打开 Windows 的设备管理器，查看 Kinect 是否被识别")
    print("  - 确保 Kinect for Windows SDK 2.0 已安装")
    print("  - 尝试重新插拔 Kinect USB 和电源")
    kinect.close()
    cv2.destroyAllWindows()
    exit(1)
else:
    print(f"✓ Body Frame Reader 已初始化: {type(kinect._body_frame_reader)}")
    print(f"  _body_frame_data: {kinect._body_frame_data is not None}")
    print(f"  _body_frame_lock: {kinect._body_frame_lock is not None}")
    print(f"  _last_body_frame_time: {kinect._last_body_frame_time}")
    print(f"  _last_body_frame_access: {kinect._last_body_frame_access}")
    
    # 检查事件处理线程
    if hasattr(kinect, '_handles'):
        print(f"  事件句柄数量: {len(kinect._handles) if kinect._handles else 0}")

print("=" * 50)

# 等待几秒让 Kinect 稳定
print("\n等待 Kinect 准备就绪...")
import time
time.sleep(2)
print("开始主循环...")

# --- 主循环 ---
print("\nKinect 骨骼追踪已启动...")
print("按 'q' 键退出程序")
print("手部状态: 红色圆圈=握拳, 绿色圆圈=张开, 蓝色圆圈=套索")
print(f"Kinect 最大追踪人数: {kinect.max_body_count}")
print("-" * 50)

# 保存最后一帧彩色图像
last_color_img = None
frame_count = 0
body_frame_count = 0
color_frame_count = 0

try:
    while True:
        frame_count += 1
        
        # 1. 获取彩色帧
        has_color = kinect.has_new_color_frame()
        if has_color:
            color_frame_count += 1
            frame = kinect.get_last_color_frame()
            if frame is not None:
                # Kinect 传回的是一维数组，需要 reshape 成 (1080, 1920, 4)
                frame = frame.reshape((1080, 1920, 4)).astype(np.uint8)
                # 取出前3个通道 (BGRA -> BGR)，因为 OpenCV 使用 BGR
                full_img = frame[:, :, 0:3].copy()
                # 立即缩放到显示尺寸 (960x540)
                last_color_img = cv2.resize(full_img, (960, 540))
                if color_frame_count % 30 == 0:
                    print(f"[彩色帧] 已接收 {color_frame_count} 帧")
        
        # 2. 使用事件系统获取骨骼帧
        if kinect.has_new_body_frame() and last_color_img is not None:
            bodies = kinect.get_last_body_frame()
            
            if bodies is not None:
                tracked_bodies = []
                for i in range(0, kinect.max_body_count):
                    body = bodies.bodies[i]
                    if body.is_tracked:
                        tracked_bodies.append((i, body))
                
                # 绘制所有被追踪的人体
                for idx, (body_id, body) in enumerate(tracked_bodies):
                    try:
                        draw_body_on_image(body, last_color_img, idx)
                    except Exception as e:
                        pass
                
                # 显示追踪到的人数
                if len(tracked_bodies) > 0:
                    cv2.putText(last_color_img, f"Tracking {len(tracked_bodies)} Person(s)", 
                              (10, 50), cv2.FONT_HERSHEY_SIMPLEX, 
                              1.2, (255, 255, 0), 3)
                else:
                    cv2.putText(last_color_img, "No Body - Stand 1.5-3m from Kinect", 
                              (10, 50), cv2.FONT_HERSHEY_SIMPLEX, 
                              0.8, (0, 0, 255), 2)



        # 3. 显示结果 (已经是960x540了)
        if last_color_img is not None:
            cv2.imshow('Kinect V2 Body Tracking', last_color_img)

        # 按 'q' 键退出
        if cv2.waitKey(1) & 0xFF == ord('q'):
            break
            

            
except KeyboardInterrupt:
    print("\n程序被用户中断")

# 释放资源
kinect.close()
cv2.destroyAllWindows()