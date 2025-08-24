# %%
from pathlib import Path
import numpy as np
import pytest
from kitti_odom_2012_dataloader import PointCloudLoader, FrameID

base_dirs = sorted(Path("/ws/data/kitti/sequences").iterdir())
# 只有 0-10 有真值, 后面就没有了
base_dirs = [d for d in base_dirs if d.is_dir() and d.name.isdigit()][:11]

POINT_NDIM = 4  # x, y, z, intensity
POSE_SHAPE = (4, 4)


# %%
def test_init():
    for base_dir in base_dirs:
        loader = PointCloudLoader(str(base_dir))
        assert len(loader) > 0


# %%
def test_getitem():
    for base_dir in base_dirs:
        loader = PointCloudLoader(str(base_dir))
        random_indices = np.random.randint(0, len(loader), size=5)
        for idx in random_indices:
            pc, pose = loader[int(idx)]
            assert isinstance(pc, np.ndarray) and pc.shape[1] == POINT_NDIM
            assert isinstance(pose, np.ndarray) and pose.shape == POSE_SHAPE


# %%
def test_slice():
    for base_dir in base_dirs:
        loader = PointCloudLoader(str(base_dir))
        start = np.random.randint(0, len(loader) - 10)
        end = start + 10
        step = np.random.randint(1, 3)
        rets = list(loader[start:end:step])
        assert len(rets) == 10 // step
        for pc, pose in rets:
            assert isinstance(pc, np.ndarray) and pc.shape[1] == POINT_NDIM
            assert isinstance(pose, np.ndarray) and pose.shape == POSE_SHAPE


# %%
def test_numpy_index():
    READLEN = 5
    for base_dir in base_dirs:
        loader = PointCloudLoader(str(base_dir))
        indices = np.random.randint(0, len(loader), size=READLEN)
        rets = list(loader[indices])
        assert len(rets) == READLEN
        for pc, pose in rets:
            assert isinstance(pc, np.ndarray) and pc.shape[1] == POINT_NDIM
            assert isinstance(pose, np.ndarray) and pose.shape == POSE_SHAPE


# %%
def test_invalid_index():
    for base_dir in base_dirs:
        loader = PointCloudLoader(str(base_dir))
        with pytest.raises(IndexError):
            _ = loader[len(loader)]  # 访问越界
        with pytest.raises(TypeError):
            _ = loader["invalid"]  # 非法类型
        with pytest.raises(TypeError):
            _ = loader[1.5]  # 非法类型
        with pytest.raises(TypeError):
            _ = loader[np.array([1.0, 2.0])]  # 非法类型


# %%
def test_iteration():
    READLEN = 5
    for base_dir in base_dirs:
        loader = PointCloudLoader(str(base_dir))
        cnt = 0
        for pc, pose in loader:
            assert isinstance(pc, np.ndarray) and pc.shape[1] == POINT_NDIM
            assert isinstance(pose, np.ndarray) and pose.shape == POSE_SHAPE
            cnt += 1
            if cnt >= READLEN:
                break
        assert cnt == READLEN


# %%
def test_frame_id():
    for base_dir in base_dirs:
        # init with different frame_id and read
        PointCloudLoader(str(base_dir))
        PointCloudLoader(str(base_dir), frame_id=FrameID.BASE_LINK)
        PointCloudLoader(str(base_dir), frame_id=FrameID.MAP_KITTI)
        PointCloudLoader(str(base_dir), frame_id=FrameID.MAP_FLU)
        with pytest.raises(TypeError):
            PointCloudLoader(str(base_dir), frame_id="invalid")

        # set different frame_id
        loader = PointCloudLoader(str(base_dir))
        loader.frame_id = FrameID.BASE_LINK
        loader.frame_id = FrameID.MAP_KITTI
        loader.frame_id = FrameID.MAP_FLU
        with pytest.raises(TypeError):
            loader.frame_id = "invalid"

        # read with different frame_id
        loader = PointCloudLoader(str(base_dir))
        random_indices = np.random.randint(0, len(loader), size=5)
        for idx in random_indices:
            pc, pose = loader[int(idx)]
            assert isinstance(pc, np.ndarray) and pc.shape[1] == POINT_NDIM
            assert isinstance(pose, np.ndarray) and pose.shape == POSE_SHAPE
        loader.frame_id = FrameID.BASE_LINK
        for idx in random_indices:
            pc, pose = loader[int(idx)]
            assert isinstance(pc, np.ndarray) and pc.shape[1] == POINT_NDIM
            assert isinstance(pose, np.ndarray) and pose.shape == POSE_SHAPE
        loader.frame_id = FrameID.MAP_KITTI
        for idx in random_indices:
            pc, pose = loader[int(idx)]
            assert isinstance(pc, np.ndarray) and pc.shape[1] == POINT_NDIM
            assert isinstance(pose, np.ndarray) and pose.shape == POSE_SHAPE
        loader.frame_id = FrameID.MAP_FLU
        for idx in random_indices:
            pc, pose = loader[int(idx)]
            assert isinstance(pc, np.ndarray) and pc.shape[1] == POINT_NDIM
            assert isinstance(pose, np.ndarray) and pose.shape == POSE_SHAPE

        loader.frame_id = FrameID.BASE_LINK
        cld_1, pose_1 = loader[0]
        loader.frame_id = FrameID.MAP_KITTI
        cld_2, pose_2 = loader[0]
        loader.frame_id = FrameID.MAP_FLU
        cld_3, pose_3 = loader[0]
        assert not np.allclose(pose_1, pose_2), (
            f"Different frame_id should give different poses, but got same for {base_dir}"
        )
        assert not np.allclose(pose_1, pose_3), (
            f"Different frame_id should give different poses, but got same for {base_dir}"
        )
        assert not np.allclose(pose_2, pose_3), (
            f"Different frame_id should give different poses, but got same for {base_dir}"
        )
        assert not np.allclose(cld_1, cld_2), (
            f"Different frame_id should give different pointclouds, but got same for {base_dir}"
        )
        assert not np.allclose(cld_1, cld_3), (
            f"Different frame_id should give different pointclouds, but got same for {base_dir}"
        )
        assert not np.allclose(cld_2, cld_3), (
            f"Different frame_id should give different pointclouds, but got same for {base_dir}"
        )
