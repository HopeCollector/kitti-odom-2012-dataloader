# KITTI Odometry 2012 点云数据加载器

> 轻松读取 KITTI Odometry 2012 数据集的点云数据与位姿信息。

> **数据集主页**：[KITTI Odometry Benchmark](http://www.cvlibs.net/datasets/kitti/eval_odometry.php)

## 项目简介

本项目旨在为 KITTI Odometry 2012 数据集提供高效、易用的点云数据加载器，支持多种坐标系转换、迭代访问、切片操作等功能，适用于自动驾驶、SLAM、三维重建等场景。

## 特性

- **多坐标系支持**  
  - `BASE_LINK`：车辆本地坐标系  
  - `MAP_KITTI`：KITTI官方全局坐标系（RDF）  
  - `MAP_FLU`：常用FLU全局坐标系
- **迭代器与切片**：支持迭代、切片、随机访问
- **Numpy 兼容**：可直接从 numpy 数组读取
- **数据集长度获取**：支持 `len()` 方法

## 安装

建议使用 [uv](https://github.com/astral-sh/uv) 或 pip 安装依赖：

```bash
uv pip install -e .
```

或直接使用 pip：

```bash
pip install kitti-odom-2012-dataloader
```

## 快速上手

```python
from kitti_odom_2012_dataloader import PointCloudLoader, FrameID

loader = PointCloudLoader("/path/to/kitti/sequences/00", frame_id=FrameID.MAP_FLU)
cld, pose = loader[0]  # 读取第一个点云及其位姿

# 迭代访问前10帧
for cld, pose in loader[:10]:
    # 处理点云和位姿
    pass

# 获取数据集长度
print(len(loader))
```

## C++/pybind11 示例

本项目支持通过 pybind11 在 C++ 中直接调用 Python 加载器，适合需要与 C++ 工程集成的场景。  
示例代码见 `example/cpp/main.cc`，需确保 `root` 路径指向合法的 KITTI 数据集目录。

### 构建与运行步骤

1. **激活 Python 虚拟环境**（确保已安装 kitti-odom-2012-dataloader 和 pybind11）
2. 修改 `main.cc` 第 18 行，将 `root` 变量设置为你的数据集路径，例如 `/ws/data/kitti/sequences/00`
3. 构建项目：
   ```bash
   cd example/cpp
   cmake -S . -B build
   cmake --build build
   ```
4. 运行示例：
   ```bash
   ./build/embed_loader
   ```

运行后会输出数据集长度、点云和位姿的 shape。

### 主要代码逻辑

- 启动 Python 解释器  
  ```cpp
  #include <pybind11/embed.h>
  namespace py = pybind11;
  py::scoped_interpreter guard{};
  ```
- 导入 `kitti_odom_2012_dataloader` 模块  
  ```cpp
  py::module_ kd = py::module_::import("kitti_odom_2012_dataloader");
  py::object PointCloudLoader = kd.attr("PointCloudLoader");
  py::object FrameID = kd.attr("FrameID");
  ```
- 创建 `PointCloudLoader` 实例  
  ```cpp
  const char* root = "/ws/data/kitti/sequences/00";
  py::object loader =
    PointCloudLoader(root, py::arg("frame_id") = FrameID.attr("MAP_FLU"));
  ```
- 读取数据集长度  
  ```cpp
  std::size_t n = loader.attr("__len__")().cast<std::size_t>();
  std::cout << "dataset length = " << n << "\n";
  ```
- 读取点云和位姿，并打印 shape  
  ```cpp
  py::tuple item0 = loader[py::int_(0)];
  py::array_t<float> cld = item0[0].cast<py::array_t<float>>();
  py::array_t<double> pose = item0[1].cast<py::array_t<double>>();
  std::cout << "points shape = (" << cld.shape(0) << ", " << cld.shape(1) << ")\n";
  std::cout << "pose shape   = (" << pose.shape(0) << ", " << pose.shape(1) << ")\n";
  ```
- 迭代前 10 帧（可选）  
  ```cpp
  for (py::size_t i = 0; i < 10 && i < n; ++i) {
    py::tuple it = loader[py::int_(i)];
    // 可在此处理点云和位姿
  }
  ```

详细代码见 `example/cpp/main.cc`。

## 坐标系说明

- `BASE_LINK`：车辆本地坐标系，点云经过标定矩阵变换
- `MAP_KITTI`：KITTI官方全局坐标系（RDF），点云经过全局位姿变换
- `MAP_FLU`：常用FLU全局坐标系，点云经过RDF到FLU的转换

可通过 `frame_id` 参数或属性切换坐标系：

```python
loader.frame_id = FrameID.MAP_FLU
cld, pose = loader[0]
```

## API 说明

- [`PointCloudLoader`](src/kitti_odom_2012_dataloader/pointcloud.py)：主加载器类，支持索引、切片、迭代等操作
- [`FrameID`](src/kitti_odom_2012_dataloader/pointcloud.py)：坐标系枚举类型
- [`get_lidar_files`](src/kitti_odom_2012_dataloader/basic.py)：获取点云文件列表
- [`read_lidar`](src/kitti_odom_2012_dataloader/basic.py)：读取单帧点云
- [`load_calib_matrix`](src/kitti_odom_2012_dataloader/basic.py)：读取标定矩阵
- [`load_global_poses`](src/kitti_odom_2012_dataloader/basic.py)：读取全局位姿
- [`transform_point_cloud`](src/kitti_odom_2012_dataloader/basic.py)：点云坐标变换

## 数据格式

- 点云数据 shape: `[N, 4]`，分别为 `[x, y, z, intensity]`
- 位姿矩阵 shape: `[4, 4]`

## 依赖

- numpy

开发/测试依赖（见 [pyproject.toml](pyproject.toml)）：
- open3d
- matplotlib
- pytest
- ipykernel
- ruff

## 测试

项目自带单元测试，运行：

```bash
uv pip install .[dev]
uv run pytest
```

## 更新日志

- **v0.1.0**：初始版本，实现基础功能