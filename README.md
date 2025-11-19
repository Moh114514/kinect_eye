# Kinect V2 多人骨骼追踪系统

基于 Python 和 pykinect2 实现的 Kinect V2 实时多人骨骼追踪与可视化系统。

![Python](https://img.shields.io/badge/Python-3.10.11-blue.svg)
![OpenCV](https://img.shields.io/badge/OpenCV-4.12.0-green.svg)
![Platform](https://img.shields.io/badge/Platform-Windows-lightgrey.svg)

## 📋 项目简介

本项目实现了基于 Kinect V2 传感器的实时人体骨骼追踪系统，支持最多 6 人同时识别，具备完整的可视化效果和手势识别功能。

### ✨ 主要特性

- 🎯 **实时骨骼追踪**: 25个关节点的完整人体骨架识别
- 👥 **多人识别**: 同时追踪最多6人，不同颜色区分
- 🤚 **手势识别**: 支持握拳、张开、套索三种手势状态
- 📊 **高识别率**: 支持推断状态关节，提高部分遮挡场景识别率
- 🎨 **可视化**: 实时显示彩色视频流叠加骨骼线条和关节点

## 🛠️ 技术栈

| 组件 | 版本 |
|------|------|
| Python | 3.10.11 (64-bit) |
| pykinect2 | 0.1.0 |
| OpenCV | 4.12.0.88 |
| NumPy | 2.2.6 |
| comtypes | 1.1.14 |
| Kinect SDK | 2.0 |

## 📦 安装要求

### 硬件要求
- Kinect V2 传感器
- Windows 操作系统（Kinect SDK 2.0 仅支持 Windows）
- USB 3.0 接口

### 软件依赖

1. **安装 Kinect SDK 2.0**
   - 下载地址: [Microsoft Kinect SDK 2.0](https://www.microsoft.com/en-us/download/details.aspx?id=44561)

2. **创建 Python 虚拟环境**
   ```powershell
   python -m venv kinect_eye
   .\kinect_eye\Scripts\Activate.ps1
   ```

3. **安装 Python 依赖**
   ```powershell
   pip install pykinect2
   pip install opencv-python
   pip install numpy
   pip install comtypes
   ```

## ⚙️ 库文件修改

由于 pykinect2 库存在兼容性问题，需要手动修改以下文件：

### 1. PyKinectV2.py (第 2216 行)
```python
# 原代码:
assert sizeof(tagSTATSTG) == 72

# 修改为:
import sys
if sys.maxsize > 2**32:
    assert sizeof(tagSTATSTG) == 80
else:
    assert sizeof(tagSTATSTG) == 72
```

### 2. PyKinectV2.py (第 2868 行)
```python
# 注释掉:
# _check_version('')
```

### 3. PyKinectRuntime.py (9 处位置)
```python
# 替换所有的:
time.clock() → time.perf_counter()
```

### 4. PyKinectRuntime.py (第 271 和 438 行)
```python
# 替换:
numpy.object → object
```

详细修改说明请参考 [项目开发总结.md](./项目开发总结.md)

## 🚀 运行程序

```powershell
python kinect_skeleton.py
```

### 操作说明
- 站在 Kinect 前方 **1.5-3 米** 距离
- 按 **'q'** 键退出程序

### 可视化说明
- **骨骼线条**: 不同人用不同颜色（绿/蓝/黄/粉/橙/紫）
- **关节点**: 实心圆=完全追踪，空心圆=推断状态
- **手势状态**: 红色圆圈=握拳，绿色圆圈=张开，蓝色圆圈=套索
- **人体ID**: 头部上方显示 "Person 1", "Person 2" 等

## 📁 项目结构

```
实验2/
├── kinect_skeleton.py          # 主程序
├── 项目开发总结.md              # 详细技术文档
├── README.md                   # 本文件
├── .gitignore                  # Git 忽略配置
└── kinect_eye/                 # 虚拟环境（不上传Git）
    ├── Lib/
    │   └── site-packages/
    │       └── pykinect2/       # 需要修改的库文件
    └── Scripts/
```

## 🐛 常见问题

### 1. AssertionError: 80
**原因**: 64位系统兼容性问题  
**解决**: 修改 PyKinectV2.py 第 2216 行（见上文）

### 2. time.clock() 不存在
**原因**: Python 3.8+ 废弃了该函数  
**解决**: 全局替换为 time.perf_counter()

### 3. 骨骼不显示
**原因**: 坐标缩放问题  
**解决**: 已在代码中修复，确保绘制和显示在同一尺寸图像上

### 4. 内存访问违规
**原因**: COM接口线程安全问题  
**解决**: 使用事件系统 `has_new_body_frame()` 和 `get_last_body_frame()`

## 📊 性能指标

- 帧率: ~30 FPS
- 延迟: <100ms
- 最大追踪人数: 6人
- 关节点数量: 25个/人
- 骨骼连接数: 30条/人

## 📚 参考资料

- [Kinect SDK 2.0 官方文档](https://docs.microsoft.com/en-us/previous-versions/windows/kinect/dn799271(v=ieb.10))
- [pykinect2 GitHub 仓库](https://github.com/Kinect/PyKinect2)
- [OpenCV 官方文档](https://docs.opencv.org/)

## 📝 更新日志

### v1.0.0 (2025-11-20)
- ✅ 实现基础骨骼追踪功能
- ✅ 修复 64位兼容性问题
- ✅ 修复 Python 3.8+ 兼容性
- ✅ 实现多人识别（最多6人）
- ✅ 提高识别率（支持推断状态）
- ✅ 添加手势识别功能
- ✅ 完善可视化效果

## 👨‍💻 作者

- GitHub: [@Moh114514](https://github.com/Moh114514)

## 📄 许可证

本项目仅供学习交流使用。

## 🙏 致谢

感谢 Microsoft 提供的 Kinect SDK 和开源社区的 pykinect2 库。

---

**注意**: 本项目需要 Kinect V2 硬件设备，请确保正确安装驱动和 SDK。
