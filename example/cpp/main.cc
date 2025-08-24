// embed_loader.cpp
#include <pybind11/embed.h>  // pybind11::scoped_interpreter, module_, etc.
#include <pybind11/numpy.h>

#include <iostream>

namespace py = pybind11;

int main() {
  // 1) 启动 Python 解释器
  py::scoped_interpreter guard{};

  // 2) 导入 kitti_odom_2012_dataloader 模块
  py::module_ kd = py::module_::import("kitti_odom_2012_dataloader");
  py::object PointCloudLoader = kd.attr("PointCloudLoader");
  py::object FrameID = kd.attr("FrameID");

  // 3) 创建 Loader 实例（改成你的真实路径）
  const char* root = "/ws/data/kitti/sequences/00";
  py::object loader =
      PointCloudLoader(root, py::arg("frame_id") = FrameID.attr("MAP_FLU"));

  // 4) 打印长度
  std::size_t n = loader.attr("__len__")().cast<std::size_t>();
  std::cout << "dataset length = " << n << "\n";

  // 5) 读取第 0 帧
  py::tuple item0 = loader[py::int_(0)];
  py::array_t<float> cld =
      item0[0].cast<py::array_t<float>>();  // numpy.ndarray (N,4) 或 (N,3)
  py::array_t<double> pose =
      item0[1].cast<py::array_t<double>>();  // numpy.ndarray (4,4)

  std::cout << "points shape = (" << cld.shape(0) << ", " << cld.shape(1)
            << ")\n";
  std::cout << "pose shape   = (" << pose.shape(0) << ", " << pose.shape(1)
            << ")\n";

  // 6) 迭代前 10 帧
  for (py::size_t i = 0; i < 10 && i < n; ++i) {
    py::tuple it = loader[py::int_(i)];
    // 这里只演示能拿到对象，不做额外处理
  }
  return 0;
}