# Copyright (c) 2020, NVIDIA CORPORATION.  All rights reserved.
#
# NVIDIA CORPORATION and its licensors retain all intellectual property
# and proprietary rights in and to this software, related documentation
# and any modifications thereto.  Any use, reproduction, disclosure or
# distribution of this software and related documentation without an express
# license agreement from NVIDIA CORPORATION is strictly prohibited.

import os
import sys
from setuptools import setup, find_packages
from torch.utils.cpp_extension import BuildExtension, CUDAExtension


ROOT_DIR = os.path.dirname(os.path.abspath(__file__))

c_flags = ['-DNVDR_TORCH']
nvcc_flags = ['-DNVDR_TORCH', '-lineinfo']

if os.name == 'nt':
    c_flags += ['/wd4067', '/wd4624']
    lib_dir = os.path.join(ROOT_DIR, 'lib')
else:
    lib_dir = None

if 'TORCH_CUDA_ARCH_LIST' not in os.environ:
    os.environ['TORCH_CUDA_ARCH_LIST'] = ''


sources_cuda = [
    'nvdiffrast/common/cudaraster/impl/Buffer.cpp',
    'nvdiffrast/common/cudaraster/impl/CudaRaster.cpp',
    'nvdiffrast/common/cudaraster/impl/RasterImpl_kernel.cu',
    'nvdiffrast/common/cudaraster/impl/RasterImpl.cpp',
    'nvdiffrast/common/common.cpp',
    'nvdiffrast/common/rasterize.cu',
    'nvdiffrast/common/interpolate.cu',
    'nvdiffrast/common/texture_kernel.cu',
    'nvdiffrast/common/texture.cpp',
    'nvdiffrast/common/antialias.cu',
    'nvdiffrast/torch/torch_bindings.cpp',
    'nvdiffrast/torch/torch_rasterize.cpp',
    'nvdiffrast/torch/torch_interpolate.cpp',
    'nvdiffrast/torch/torch_texture.cpp',
    'nvdiffrast/torch/torch_antialias.cpp',
]

sources_gl = [
    'nvdiffrast/common/common.cpp',
    'nvdiffrast/common/glutil.cpp',
    'nvdiffrast/common/rasterize_gl.cpp',
    'nvdiffrast/torch/torch_bindings_gl.cpp',
    'nvdiffrast/torch/torch_rasterize_gl.cpp',
]


ld_flags_cuda = []
ld_flags_gl = []

if os.name == 'posix':
    ld_flags_gl = ['-lGL', '-lEGL']
elif os.name == 'nt':
    libs = ['gdi32.lib', 'opengl32.lib', 'user32.lib', 'setgpu.lib']
    ld_flags_gl = [f'/LIBPATH:{lib_dir}'] + libs


ext_modules = []

ext_cuda = CUDAExtension(
    name='nvdiffrast.torch._cuda_rast',
    sources=sources_cuda,
    extra_compile_args={
        'cxx': c_flags,
        'nvcc': nvcc_flags,
    },
    extra_link_args=ld_flags_cuda,
)
ext_modules.append(ext_cuda)

ext_gl = CUDAExtension(
    name='nvdiffrast.torch._gl_rast',
    sources=sources_gl,
    extra_compile_args={
        'cxx': c_flags,
        'nvcc': nvcc_flags,
    },
    extra_link_args=ld_flags_gl,
)
ext_modules.append(ext_gl)


with open("README.md", "r") as fh:
    long_description = fh.read()

setup(
    name="nvdiffrast",
    version='0.3.5',
    author="Samuli Laine",
    author_email="slaine@nvidia.com",
    description="nvdiffrast - modular primitives for high-performance differentiable rendering",
    long_description=long_description,
    long_description_content_type="text/markdown",
    url="https://github.com/NVlabs/nvdiffrast",
    packages=find_packages(),
    ext_modules=ext_modules,
    cmdclass={
        'build_ext': BuildExtension
    },
    install_requires=['numpy'],  # note: can't require torch here as it will install torch even for a TensorFlow container
    classifiers=[
        "Programming Language :: Python :: 3",
        "Operating System :: OS Independent",
    ],
    python_requires='>=3.6',
)
