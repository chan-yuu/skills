# fast_ws

## 1. 项目概述

`fast_ws` 是面向 ROS 2 Humble 的激光惯性 SLAM 工作区源码集合，同时支持 Hesai
JT16（点云 + 内置 IMU）与 RoboSense 系列激光雷达，并提供 BCR Bot + Gazebo Classic
仿真环境。仓库包含 Hesai/RoboSense 传感器驱动、公共消息、FAST-LIO、FAST-LIVO2 和
仿真模型，可应用于以下场景：

- **实车 LiDAR-IMU 建图与先验地图定位**：基于 Hesai JT16 或 RoboSense 激光雷达
  实时数据运行 FAST-LIO 或 FAST-LIVO2，构建点云地图并在已建地图中进行重定位。
- **Gazebo 中的点云、IMU、相机和运动控制联调**：在 BCR Bot 仿真环境中完成 SLAM
  与导航闭环验证，无需实车即可验证配置与外参。
- **FAST-LIVO2 视觉增强与后端优化**：按需启用相机、关键帧重定位和位姿图后端，
  满足对视觉约束或回环闭合有要求的场景。

本仓库是工作区的源码部分，不包含 `build/`、`install/`、`log/`、地图或 rosbag。

## 2. 原理

本仓库集成了两套可独立运行的 LiDAR 惯性 SLAM 算法实现：FAST-LIO 与 FAST-LIVO2。
两者都以 LiDAR + IMU 为基本传感器，通过紧耦合方式估计载体位姿，但在地图表示、
视觉扩展和后端能力上存在差异。

### 2.1 FAST-LIO

FAST-LIO 是 LiDAR-IMU 紧耦合里程计，采用迭代误差状态卡尔曼滤波（IESKF）框架，
地图使用增量 k-d tree。

#### 2.1.1 状态估计框架

状态向量包含旋转、位置、速度、IMU 零偏和重力分量。以 IMU 前向传播作为预测，
以点云与地图的点面距离作为观测，通过迭代误差状态卡尔曼滤波更新状态。

##### 2.1.1.1 前向传播

IMU 先对状态和协方差前向传播，得到当前扫描时刻的先验估计；同一套传播结果同时
用于扫描内逐点运动补偿（去畸变），消除运动导致的点云变形。

##### 2.1.1.2 观测更新

点云降采样后与增量地图建立点面约束，通过迭代误差状态卡尔曼滤波更新旋转、位置、
速度、IMU 零偏和重力，直至迭代收敛。

#### 2.1.2 地图表示

地图使用增量 k-d tree（ikd-tree），支持边运行边插入点、局部地图裁剪和动态再平衡，
从而在大场景下保持近实时性。地图最终可保存为 PCD 和关键帧。

#### 2.1.3 建图与定位两种模式

同一节点通过 `localization_mode` 切换模式：

- **建图**：增量更新地图、保存 PCD 和关键帧；
- **定位**：加载只读先验地图，通过关键帧粗到精匹配获得初始位姿，跟丢后自动重定位。

### 2.2 FAST-LIVO2

FAST-LIVO2 在 LiDAR-IMU 主链上加入可选视觉直接法，地图使用体素八叉树，并扩展了
ScanContext 重定位与可选位姿图后端。

#### 2.2.1 LiDAR-IMU 主链

IMU 完成传播和点云去畸变后，LiDAR 点与体素八叉树中的局部平面建立残差并进行迭代
滤波更新，得到 LiDAR-IMU 里程计。

#### 2.2.2 视觉直接法（可选）

启用相机时，将带深度的地图点投影到图像，在多层图像金字塔上最小化光度残差，
LIO 与 VIO 更新同一个状态，从而在弱纹理或退化场景下补充约束。

#### 2.2.3 地图表示

地图采用体素八叉树，与关键帧地图配合使用。关键帧保存点云和位姿，并生成
ScanContext 描述子用于场景识别。

#### 2.2.4 关键帧与重定位

定位时先用 ScanContext 描述子寻找候选关键帧，再用 ICP 精配准，得到无需手动初值的
全局重定位能力。

#### 2.2.5 回环检测与位姿图后端（可选）

建图时可选用回环检测，安装 GTSAM 后可启用位姿图优化。`vikit` 视觉前端已内联，
无需再单独构建旧的 `rpg_vikit`。

#### 2.2.6 建图与定位两种模式

同一节点通过 `localization.mode` 切换模式：

- **建图**：增量更新体素地图、保存关键帧和 `global_map.pcd`；
- **定位**：加载关键帧目录作为只读先验，ScanContext + ICP 完成初始位姿估计。

### 2.3 FAST-LIO 与 FAST-LIVO2 的区别

| 特性 | FAST-LIO | FAST-LIVO2 |
| --- | --- | --- |
| 传感器 | LiDAR + IMU | LiDAR + IMU + 可选相机 |
| 状态估计 | IESKF | IESKF |
| 地图表示 | 增量 k-d tree | 体素八叉树 + 关键帧 |
| 视觉前端 | 无 | 直接法（内联 vikit） |
| 重定位 | 关键帧粗到精匹配 | ScanContext + ICP |
| 回环检测 | 无 | 可选（需 GTSAM） |
| 位姿图后端 | 无 | 可选 GTSAM iSAM2 |
| 关键帧格式 | 定长记录 + magic | 变长记录，无 magic |
| 依赖 | 更少 | 更多（OpenCV、Sophus、Boost.Thread、fmt） |
| 适用场景 | 只需 LiDAR + IMU，链路短 | 需要相机、鲁棒重定位或回环 |

### 2.4 选择建议

- 只需要 LiDAR + IMU、追求链路简单和依赖最少时，选 **FAST-LIO**；
- 需要相机、体素平面、ScanContext 重定位或可选回环后端时，选 **FAST-LIVO2**。

FAST-LIO 和 FAST-LIVO2 是两套可独立运行的 SLAM 实现，不应在同一组传感器话题上
同时启动。

> 注意：目录名是 `fast_livo2`，但 `package.xml` 中的 ROS 包名是 `fast_livo`。
> `colcon --packages-select` 和 `ros2 launch` 都必须使用 `fast_livo`。

## 3. 系统数据流

```text
实车
RoboSense LiDAR
  └─ driver_lidar_rs ── /rslidar/points + /rslidar/imu ──┐
                                                          │
Hesai JT16                                                ├─ FAST-LIO ── 位姿/TF/轨迹/地图
  └─ hesai_ros_driver ── /lidar1/points + /imu/lidar1 ───┤
                                                          └─ FAST-LIVO2 ─ 位姿/TF/轨迹/地图
实车相机（可选）                                              (+ 视觉更新/回环)
  └─ /camera/image ───────────────────────────────────────┘
仿真
BCR Bot + Gazebo ────── /bcr_bot/points + /bcr_bot/imu
                  └───── /bcr_bot/rgb_camera/image_raw
```

- **实车**：RoboSense 激光雷达经 `driver_lidar_rs`、Hesai JT16 经 `hesai_ros_driver`
  输出点云 + IMU；可选相机图像供 FAST-LIVO2 视觉融合。
- **算法**：点云/IMU/图像送入 FAST-LIO 或 FAST-LIVO2，输出位姿、TF、轨迹和地图。
- **仿真**：BCR Bot 在 Gazebo 中直接生成点云、IMU、RGB 图像、里程计和真值，
  不经过实车驱动，同样接入 FAST-LIO 或 FAST-LIVO2。

## 4. 仓库结构

```text
fast_ws/
├── common/                    公共 C++ 工具库：日志、诊断、队列、运动与 ROS 工具
├── depthink_msgs/             车辆系统自定义 msg/srv 接口集合
│   ├── sensing_msgs/          IMU、RTK/GNSS、Radar、LiDAR packet 等传感器消息
│   ├── localization_msgs/     融合定位输出
│   ├── diagnose_msgs/         错误码与诊断消息
│   └── ...                    底盘、控制、地图、规划、感知、系统等接口
├── hesaiDriver/               Hesai LiDAR SDK 2.0 与 ROS 2 驱动
├── driver_lidar_rs/           RoboSense LiDAR ROS 2 驱动（基于 rs_driver）
├── fast_lio/                  FAST-LIO2 的 ROS 2 建图/定位实现
├── fast_livo2/                FAST-LIVO2 的 ROS 2 建图/定位实现（包名 fast_livo）
└── sim_bot/
    ├── bcr_bot/               BCR Bot URDF、Gazebo world、模型、传感器与 launch
    └── velodyne_simulator/    VLP-16/HDL-32E 描述和旧 Gazebo 插件源码
```

### `common/`

构建为共享库 `common`，向其他车辆软件提供统一的日志、错误码、诊断上报、固定容量
队列、单例和 ROS 话题辅助能力。它依赖 `diagnose_msgs`，并通过 `pkg-config` 查找
系统库 `jian`。FAST-LIO 不依赖此包；FAST-LIVO2 的包元数据当前声明了对它的依赖，
因此构建 FAST-LIVO2 前需要确保 `pkg-config --modversion jian` 能正常返回版本号。

### `depthink_msgs/`

只定义跨模块通信契约，不包含业务算法。SLAM 直接使用的主要是：

- `sensing_msgs`：FAST-LIVO2 可接收的自定义 IMU 数据，以及 `driver_lidar_rs` packet
  回放所需的 `LidarPacket`；
- `localization_msgs`：可选的统一定位结果输出和导航观测输入；
- `diagnose_msgs`：`common` 的诊断接口。

其余包覆盖底盘、控制、地图、感知、规划、路由、任务和系统状态，供完整车辆软件栈复用。

### `hesaiDriver/`

封装 Hesai SDK，负责从 UDP、PCAP 或串口接收原始数据，完成包解析、角度/firetime
校正，并发布标准 ROS 2 点云和 IMU。当前默认配置面向 JT16 串口模式。

### `driver_lidar_rs/`

基于 [RoboSense rs_driver](https://github.com/RoboSense-LiDAR/rs_driver) 的 ROS 2
激光雷达驱动，支持 RS16、RS32、RSBP、RSAIRY、RS-Helios、RS-Ruby、RS-M1/M2/M3、
RS-E1、RS-MX 等多种型号。默认输出带 `ring` 和逐点 `timestamp` 的 XYZIRT 点云，并在
启用 `ENABLE_IMU_DATA_PARSE` 时输出 IMU 数据。运行模式由 `config.yaml` 中的
`msg_source` 控制（在线 UDP / ROS packet / PCAP）。`driver_lidar_rs` 依赖 `rs_driver`
作为底层解析库，编译前需先将其安装到系统。

### `fast_lio/`

FAST-LIO2 的 ROS 2 重构版本，实现 LiDAR-IMU 紧耦合里程计，一个节点支持建图与定位
两种模式，并补充关键帧地图、粗到精全局重定位、跟丢自动重定位和地图/轨迹落盘。
详细参数、话题、关键帧格式和调参说明见 `fast_lio/README.md`。

### `fast_livo2/`

FAST-LIVO2 的 ROS 2 版本，在 LiDAR-IMU 主链上加入可选视觉直接法，支持 LIO 与 LIVO
两种运行模式，提供关键帧地图 + ScanContext 重定位和可选 GTSAM 位姿图后端。
详细接口、参数和算法说明见 `fast_livo2/README.md`。

### `sim_bot/`

`bcr_bot` 提供 Gazebo Classic 11 中的仓库场景和四轮车模型，默认发布 32 线点云、
200 Hz IMU、RGB 图像、里程计和真值，并接收 `/bcr_bot/cmd_vel`。数据全部由 Gazebo
物理/渲染引擎生成，不经过 Hesai/RoboSense 实车驱动。

`velodyne_simulator` 保留 VLP-16/HDL-32E 模型。其旧自定义插件包带有
`COLCON_IGNORE`，当前 BCR Bot 主链使用 `gazebo_ros_ray_sensor`；因此默认全量编译不会
构建 `velodyne_gazebo_plugins` 和元包 `velodyne_simulator`。

## 5. 接口契约

本章面向驱动与算法本身，描述它们之间的数据接口约定，与上一章的功能包组织互补。

### 5.1 驱动 → 算法：输入话题

| 数据 | 话题（默认） | 类型 | 说明 |
| --- | --- | --- | --- |
| Hesai 点云 | `/lidar1/points` | `sensor_msgs/msg/PointCloud2` | 带 `ring` 和逐点 `timestamp` |
| Hesai IMU | `/imu/lidar1` | `sensor_msgs/msg/Imu` | LiDAR 内置 IMU |
| RoboSense 点云 | `/rslidar/points` | `sensor_msgs/msg/PointCloud2` | 带 `ring` 和逐点 `timestamp` |
| RoboSense IMU | `/rslidar/imu` | `sensor_msgs/msg/Imu` | LiDAR 内置 IMU（编译时开启） |
| 相机图像 | `/camera/image` | `sensor_msgs/msg/Image` | FAST-LIVO2 视觉融合（可选） |
| 仿真点云 | `/bcr_bot/points` | `sensor_msgs/msg/PointCloud2` | 32 线点云 |
| 仿真 IMU | `/bcr_bot/imu` | `sensor_msgs/msg/Imu` | Gazebo IMU |
| 仿真图像 | `/bcr_bot/rgb_camera/image_raw` | `sensor_msgs/msg/Image` | RGB 图像 |

算法通过 YAML 中的 `common.lid_topic` / `common.imu_topic` / `common.img_topic`
配置实际订阅的话题名，需与数据源保持一致。

### 5.2 算法 → 下游：输出话题

#### 5.2.1 FAST-LIO

| 话题 | 类型 | 说明 |
| --- | --- | --- |
| `/location/fusion_location` | `nav_msgs/msg/Odometry` | LiDAR/IMU 融合里程计 |
| `/location/base_fusion_location` | `nav_msgs/msg/Odometry` | 转换到 `base_link` 的里程计 |
| `/cloud_registered` | `sensor_msgs/msg/PointCloud2` | 配准后点云（map 系） |
| `/path` | `nav_msgs/msg/Path` | 轨迹 |
| `/cloud_map` | `sensor_msgs/msg/PointCloud2` | 先验地图（仅定位模式） |
| `/location/global_match_status` | `std_msgs/msg/Int32` | 全局重定位状态，`1` 成功 `0` 失败 |

#### 5.2.2 FAST-LIVO2

| 话题 | 类型 | 说明 |
| --- | --- | --- |
| `/odom` | `nav_msgs/msg/Odometry` | `map` → `body` 位姿 |
| `/path` | `nav_msgs/msg/Path` | 轨迹 |
| `/cloud_registered` | `sensor_msgs/msg/PointCloud2` | 配准后点云（map 系） |
| `/prior_map` | `sensor_msgs/msg/PointCloud2` | 先验地图（仅定位模式） |

### 5.3 TF 契约

- `map` → `body`：算法估计的位姿；
- `body` → `lidar`：LiDAR-IMU 外参（FAST-LIO）。

### 5.4 消息字段约定

- 点云至少包含 `x/y/z`，推荐同时包含 `ring` 和逐点 `timestamp`；缺少逐点时间仍可运行，
  但运动去畸变会退化。
- FAST-LIVO2 默认使用 `sensor_msgs/msg/Imu`；如上游发布 `sensing_msgs/msg/ImuData`，
  需将 `common.imu_message_type` 和对应话题改为自定义消息链。

### 5.5 时间与外参约定

- 点云、IMU 和图像时间必须在同一时基；实时驱动使用墙钟，仿真环境使用仿真时钟。
- 建图与定位必须保持点云坐标约定、外参、时间戳策略和滤波参数一致。
- LiDAR 扫描内逐点时间决定运动去畸变质量，字段单位必须与 YAML 一致。

## 6. 常见问题

### 没有里程计输出

依次检查输入话题是否有频率、节点是否使用正确时钟、IMU 消息类型是否匹配、点云是否有
`x/y/z`、地图路径是否存在。仿真回放时，FAST-LIO 必须传 `use_sim_time:=true`；
FAST-LIVO2 的 YAML 中也必须为 `true`。

### 点云重影或轨迹快速发散

重点检查逐点时间单位、LiDAR-IMU 外参、驱动 `transform_flag` 和 IMU 坐标方向。驱动
已经变换过点云后，算法侧不能再次套用同一变换。

### 定位能启动但地图对不上

确认使用的是同一套建图/定位配置，尤其是外参、体素分辨率、frame 名称和时间戳策略。
FAST-LIVO2 还需确认 `keyframe_dir` 中存在 `keyframes.bin`、`keyframe_*.pcd` 和建图生成的
`global_map.pcd`。

### FAST-LIVO2 launch 提示参数文件不存在

不要使用当前 launch 的默认值，显式传入仓库现有的 `config_mapping.yaml` 或
`config_localization.yaml`，命令见下文。

### 全量编译卡在 `common`

`common` 需要内部系统库 `jian`。安装并让 `pkg-config --modversion jian` 可见，或者按需
只构建不依赖它的 FAST-LIO、驱动或仿真包；FAST-LIVO2 当前仍需先满足该依赖。

### `driver_lidar_rs` 编译提示找不到 `rs_driver`

`rs_driver` 没有随 `driver_lidar_rs` 一起进入工作区，需要单独克隆、编译并安装到系统。
具体命令见下文“环境准备”。

## 7. 子模块文档

- `fast_lio/README.md`：FAST-LIO 参数、话题、地图格式和重定位细节；
- `fast_livo2/README.md`：FAST-LIVO2 架构、LIO/LIVO、关键帧和回环；
- `hesaiDriver/README.md`：Hesai SDK 数据源和驱动配置；
- `driver_lidar_rs/README_CN.md`：RoboSense 驱动参数、型号支持与运行模式；
- `sim_bot/bcr_bot/README.md`：Gazebo 启动参数、传感器来源和话题；
- `depthink_msgs/README.md`：自定义消息包和接口约定。

## 8. 部署与使用

### 8.1 环境与编译

#### 基础环境

- Ubuntu 22.04；
- ROS 2 Humble；
- Gazebo Classic 11（仅仿真需要）；
- C++17、Eigen3、PCL、OpenMP；
- FAST-LIVO2 额外需要 OpenCV、Sophus、Boost.Thread 和 fmt；
- GTSAM、yaml-cpp、mimalloc、Agnocast 均为可选能力。

建议将仓库放在任意 ROS 2 工作区的 `src/` 下：

```bash
mkdir -p <workspace>/src
cd <workspace>/src
git clone <repository-url> fast_ws
cd <workspace>
source /opt/ros/humble/setup.bash
```

#### 安装 RoboSense rs_driver

`driver_lidar_rs` 依赖 RoboSense 的底层解析库
[rs_driver](https://github.com/RoboSense-LiDAR/rs_driver.git)。该库需要单独克隆并
安装到系统，之后 `driver_lidar_rs` 才能通过 `find_package(rs_driver REQUIRED)` 找到它。

```bash
# 1. 克隆 rs_driver（不要放在 ROS 2 工作区 src 下，避免被 colcon 误构建）
cd ~/third_party
mkdir -p rs_driver/build && cd rs_driver
git clone https://github.com/RoboSense-LiDAR/rs_driver.git .

# 2. 编译安装
cd build
cmake ..
make -j$(nproc)
sudo make install
sudo ldconfig
```

安装后可通过以下命令验证：

```bash
pkg-config --modversion rs_driver
```

若安装路径非 `/usr/local`，请确保该路径已加入 `CMAKE_PREFIX_PATH` 或
`PKG_CONFIG_PATH`。

#### 安装系统依赖

让 rosdep 安装能够从 `package.xml` 解析的系统依赖：

```bash
rosdep install --from-paths src --ignore-src -r -y --rosdistro humble
```

#### 构建 SLAM 主链

FAST-LIO + RoboSense 驱动：

```bash
colcon build --symlink-install \
  --packages-up-to driver_lidar_rs fast_lio
source install/setup.bash
```

FAST-LIVO2 + RoboSense 驱动：

```bash
colcon build --symlink-install \
  --packages-up-to driver_lidar_rs sensing_msgs localization_msgs fast_livo
source install/setup.bash
```

FAST-LIO + Hesai 驱动：

```bash
colcon build --symlink-install \
  --packages-up-to hesai_ros_driver fast_lio
source install/setup.bash
```

仿真：

```bash
colcon build --symlink-install \
  --packages-select bcr_bot velodyne_description
source install/setup.bash
```

全量构建和 `--packages-up-to fast_livo` 都会包含 `common`；它需要系统中可被
`pkg-config` 找到的 `jian`。FAST-LIO 不依赖 `common`，可单独构建；FAST-LIVO2 则应先
安装 `jian`，再使用上面的递归构建命令。

### 8.2 启动前必须检查

1. 根据实际雷达选择驱动：
   - Hesai：修改 `hesaiDriver/config/config.yaml`，确认数据源、设备连接、标定文件和输出话题。
   - RoboSense：修改 `driver_lidar_rs/config/config.yaml`，确认 `lidar_type`、
     `msg_source`、端口/IP、`ros_send_point_cloud_topic`/`ros_send_imu_data_topic`。
2. 选择 FAST-LIO 或 FAST-LIVO2，不要同时运行两套算法节点。
3. 核对算法 YAML 中的点云/IMU 话题和消息类型是否与数据源一致。
4. 核对 LiDAR-IMU、LiDAR-base_link 以及相机外参；建图和定位必须使用同一套外参。
5. 将地图和轨迹输出目录改成当前机器可写路径。
6. 实时驱动使用墙钟；仿真环境必须启用 `use_sim_time`。

默认实车话题已按两种驱动对齐为：

```text
driver_lidar_rs  /rslidar/points  -> FAST-LIO/FAST-LIVO2 LiDAR 输入
driver_lidar_rs  /rslidar/imu     -> FAST-LIO/FAST-LIVO2 IMU 输入

hesai_ros_driver /lidar1/points  -> FAST-LIO/FAST-LIVO2 LiDAR 输入
hesai_ros_driver /imu/lidar1     -> FAST-LIO/FAST-LIVO2 IMU 输入
```

### 8.3 实车运行

以下命令均假设已经执行：

```bash
cd <workspace>
source /opt/ros/humble/setup.bash
source install/setup.bash
```

#### 8.3.1 启动 RoboSense 驱动

```bash
ros2 launch driver_lidar_rs start.py
```

另开终端确认数据正常：

```bash
ros2 topic hz /rslidar/points
ros2 topic hz /rslidar/imu
ros2 topic echo /rslidar/points --field fields --once
```

点云至少应包含 `x/y/z`，推荐同时包含 `ring` 和逐点 `timestamp`。

#### 8.3.2 启动 Hesai 驱动

```bash
ros2 launch hesai_ros_driver start.py
```

另开终端确认数据正常：

```bash
ros2 topic hz /lidar1/points
ros2 topic hz /imu/lidar1
ros2 topic echo /lidar1/points --field fields --once
```

#### 8.3.3 FAST-LIO 定位

先将 `fast_lio/config/config_localization.yaml` 中的 `map_file_path` 改为已有 PCD 地图；
该 launch 会在地图不存在时直接拒绝启动。

```bash
ros2 launch fast_lio fast_lio_node.launch.py \
  config_file:=config_localization.yaml rviz:=true
```

默认不传 `config_file` 时也是定位配置。主要输出为：

- `/location/fusion_location`：LiDAR/IMU 融合里程计；
- `/location/base_fusion_location`：转换到 `base_link` 的里程计；
- `/cloud_registered`、`/path`、`/cloud_map`；
- `/location/global_match_status`：全局重定位状态，`1` 成功、`0` 失败。

#### 8.3.4 FAST-LIVO2 定位

先将 `fast_livo2/config/config_localization.yaml` 中的
`localization.keyframe_dir` 改为建图产生的关键帧目录；如使用单独 PCD 先验，同时设置
`localization.prior_map_path`。当前仓库没有 launch 默认引用的
`rshelios_senyun.yaml`，因此必须显式传参：

```bash
ros2 launch fast_livo fast_livo2_node.launch.py \
  params_file:=$(ros2 pkg prefix fast_livo)/share/fast_livo/config/config_localization.yaml \
  rviz:=true
```

默认配置使用 `sensor_msgs/msg/Imu`。如上游发布 `sensing_msgs/msg/ImuData`，将
`common.imu_message_type` 和对应话题改为自定义消息链。主要输出包括
`/aft_mapped_to_init`、`/path`、`/cloud_registered` 和定位模式下的 `/prior_map`；启用
对应开关后还会发布高频 `/LIVO2/imu_propagate` 和 `/location/slam_location`。

### 8.4 Gazebo 仿真

#### 8.4.1 启动 BCR Bot

```bash
ros2 launch bcr_bot gazebo.launch.py
```

无界面运行：

```bash
ros2 launch bcr_bot gazebo.launch.py gui:=false rviz:=false
```

默认传感器接口：

| 话题 | 类型 | 频率 | 说明 |
| --- | --- | --- | --- |
| `/bcr_bot/points` | `sensor_msgs/msg/PointCloud2` | 10 Hz | 32 线 3D 点云 |
| `/bcr_bot/imu` | `sensor_msgs/msg/Imu` | 200 Hz | Gazebo IMU |
| `/bcr_bot/rgb_camera/image_raw` | `sensor_msgs/msg/Image` | 20 Hz | RGB 图像 |
| `/bcr_bot/odom` | `nav_msgs/msg/Odometry` | - | 仿真里程计 |
| `/bcr_bot/p3d_ground_truth` | `nav_msgs/msg/Odometry` | 30 Hz | 世界坐标真值 |
| `/bcr_bot/cmd_vel` | `geometry_msgs/msg/Twist` | 输入 | 差速运动控制 |

可用键盘或其他控制节点向 `/bcr_bot/cmd_vel` 发布速度。完整 world、初始位姿、GUI、
RViz 和里程计源参数见 `sim_bot/bcr_bot/README.md`。

#### 8.4.2 接入 SLAM

当前仓库未包含 `run_sim_slam.sh` 所引用的 `sim_bcr_lio.yaml` 和
`sim_bcr_livo.yaml`，因此需要从现有 mapping YAML 复制一份仿真配置并至少修改：

```yaml
common:
  lid_topic: /bcr_bot/points
  imu_topic: /bcr_bot/imu
  imu_message_type: sensor_msgs/msg/Imu  # FAST-LIVO2 使用
  img_topic: /bcr_bot/rgb_camera/image_raw
```

同时设置仿真时钟、正确的传感器外参；FAST-LIVO2 LIO 模式保持 `common.img_en: 0`，
LIVO 模式设为 `1` 并填写相机内参与 LiDAR-camera 外参。然后显式传入该配置文件：

```bash
ros2 launch fast_livo fast_livo2_node.launch.py \
  params_file:=/absolute/path/to/sim_config.yaml rviz:=true
```

FAST-LIO 同理，复制其 mapping 配置，修改输入话题/外参后执行：

```bash
ros2 launch fast_lio fast_lio_node.launch.py \
  config_file:=/absolute/path/to/sim_config.yaml use_sim_time:=true rviz:=true
```

#### 8.4.3 仿真 SLAM 效果

![BCR Bot 仿真 SLAM 效果](sim_bot/bcr_bot/res/slam_effect.jpg)
