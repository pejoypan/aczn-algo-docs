# Command Usage

This document records the image processing commands, as well as the optional parameters, parameter types, default values, data ranges, precautions and other information that may need to be entered in each processing flow.

## load_image

读取单张图片

```yaml
    - load_image:
        image: image  # input
        path: xxxx    # loading path
        zero_copy: false  # optional, default true
```

- image: (*required*) [scalar] 
- path: (*required*) [scalar] specify image loading path.
- zero_copy: (*optional*) [scalar] [default: true] 输入来自 `FROM_UPSTREAM__` 时是否直接引用调用方缓冲区；`false`（或 `0`）克隆一份私有副本。上游图像非连续（ROI 视图）时始终克隆。开启时 flow 不得向该名字写回像素，否则会污染调用方传入的图像。

## load_images

读取图片列表

```yaml
    - load_images:
        images: [image, image2]  # input
        paths: [XX/XX/XX,XX/XX/XX]    # loading path
```

- images: (*required*) [sequence]
- paths: (*required*) [sequence] specify images loading paths.

## save_image

保存图片

```yaml
    - save_image:
        image: image  # input
        out_file: "X:/xxx/xxx/文件名" # output path
        tag: abc    # image label
        with_uuid: true # uuid switch
        format: jpg/png # extension
```

- image: (*required*) [scalar]
- out_file: (*optional*) [scalar] [default: current directory/xx-image_xx.png] / or \ ? should be /, (will still add 'png').
- with_uuid: (*optional*) [scalar] [default: empty] [bool] 如果开启此功能，会在图片的名字基础上增加uuid.
- format: (*optional*) [scalar] [default: png] 支持的类型：[bmp, jpg, png, ...].

## clone_image

图片拷贝

```yaml
    - clone_image:
        src: image  # input
        dst: image   # output
```
- src/dst: (*required*) [scalar]. 

## show_image

图片显示

```yaml
    - show_image:
        src: image   # input
```
- src: (*required*) [scalar].

## normalize

归一化


```yaml
    - normalize:
        src: image  # input       
        dst: image  # output    
        bounds: [lb,ub] # lower and upper bounds of the normalized data
```
- src/dst: (*required*) [scalar].   
- bounds: (*optional*) [sequence] [default: [0,255]]. 

## cvt_color

修改图片颜色空间

```yaml
    - cvt_color:
        src: image  # input       
        dst: image  # output
        dst_type: GRAY/BGR/RGB/HSV/...   # The color space type of the image
```

- src/dst: (*required*) [scalar].
- dst_type: (*required*) [scalar] the color space type should correspond to the number of image channels.

## histogram_equalizer

直方图均衡化

```yaml
    - histogram_equalizer:
        src: image  # input       
        dst: image  # output
```

- src: (*required*) [scalar] [grayscale image].
- dst: (*required*) [scalar]. 

## threshold_image 

图像阈值化

```yaml
    - threshold_image:
        src: image  # input       
        dst: image  # output
        tag: abc # thresh_str label
        thresh: digit # threshold used for binarization
        auto_mode: otsu/triangle/huang # method for automatically selecting thresholds
        type: binary/binary_inv/otsu/triangle/tozero/tozero_inv/trunc/huang # thresholding method
```

- src/dst: (*required*) [scalar].
- tag: (*optional*) [scalar] [default : empty]. 
- auto_mode: (*optional*) [scalar] [default : otsu], valid only when type is empty and thresh <= 0 and srcobj.m_data.channels() == 1.
- thresh: (*required*) [scalar].
- type: (*optional*) [sequence] [default : empty] sequence size should <= 2,requires srcobj.m_data.channels() == 1.

## dynamic_threshold

图像动态阈值化

```yaml
    - dynamic_threshold:
        src: image  # input       
        dst: image  # output
        mask: image # mask image 
        tag: abc # str_params label
        params: 
          ksize: [XX, XX] # mean filter kernel size
          light_dark: dark/light 
```
- src/dst: (*required*) [scalar].
- mask: (*optional*) [scalar] [default : empty].
- tag: (*optional*) [scalar] [default : empty]. 
- params: (*required*) [map].
- ksize: (*required*) [sequence].
- light_dark: (*optional*) [scalar] [default : dark].

## fill_image

图像元素填充

```yaml
    - fill_image:
        src: image  # input       
        dst: image  # output
        mask: image # mask image 
        scalar: [XX，XX,XX] # fill color
        tag: abc # scalar label
```
- src/dst: (*required*) [scalar]. 
- sclar: (*optional*) [scalar or sequence] [default : empty] the size of Sequence should >=3.
- mask: (*optional*) [scalar] [default : empty]，the size of mask and src must be the same.
- tag: (*optional*) [scalar] [default : empty]. 

```{note}
sclar and mask must have at least one. 
```

## image_inrange

图像像素值范围限定以及颜色空间转换

```yaml
    - image_inrange:
        src: image  # input       
        dst: image  # output
        tag: abc    # color_range or colorspace label 
        color_range: [GRAY/BGR/...,XX,XX] 
        or [GRAY/BGR/...,XX,XX,XX,XX,XX,XX] #The color space type of the image and range sequence
        colorspace: GRAY/BGR/HSV/... #The color space type of the image
        colorspace_range: [XX,XX] or [XX,XX,XX,XX,XX,XX] # range sequence

```
- src/dst:(*required*) [scalar]. 
- tag: (*optional*) [scalar] [default : empty]. 
- color_range: (*optional*) [sequence] [default : empty]，the sequence must be 3 or 7 pieces of data, the first of which is the color space type.
- colorspace: (*optional*) [scalar] [default : HSV]
- colorspace_range: (*optional*) [sequence] [default : empty]，the sequence must be 2 or 6 pieces of data, can be GRAY_range/BGR_range/HSV_range/...

```{note}
color_range and colorspace_range must have at least one. 
```

## image_roi

图像ROI区域提取

```yaml
    - image_roi:
        src: image  # input      
        dst: image  # output
        tag: abc    # ROI label 
        ROI: [[XX,XX,XX,XX]] # Each sequence includes the top-left coordinates of the ROI region and the length and width
```
- src/dst: (*required*) [scalar].
- tag: (*optional*) [scalar] [default : empty].
- ROI: (*required*) [sequence]，must be a two-dimensional sequence，each subsequence must have 4 elements.

## compare_images

图像比较

```yaml
    - compare_images:
        lhs: image   # the first comparison image
        rhs: image   # the second comparison image
        dst: image   # the result of comparison
        offset: digit # the offset for the second image 
        cmpop: eq/gt/ge/lt/le/ne/==/>/>=/</<=/!= # the type of compare operation
```
- src/dst/dst: (*required*) [scalar].
- offset: (*optional*) [scalar] [default : 0.0].
- cmpop: (*optional*) [scalar] [default : lt or < ].

```{note}
lhs and rhs must have the same size. 
```

## image_smoothing

图像平滑

```yaml
    - image_smoothing:
        src: image  # input      
        dst: image  # output
        tag: abc    # params label 
        params: 
          type: gaussian/median/custom_sym/... # filter type
          dst_size: XX or [XX, XX] # pyrdown times or size for output image
          kernel_size: XX or [XX, XX] # filter size
          sigma: XX or [XX, XX] 
          theta: XX 
          lambda: XX
          gamma: XX
          kenel: [XX, XX, XX, ...]
```
- src/dst: (*required*) [scalar].
- tag: (*optional*) [scalar] [default : empty].
- params: (*required*) [map].
  - type：(*required*) [scalar].
  - dst_size: (*required when node["type"] is pyrdown*) [scalar or sequence]; If dst_size is scalar, it represents pyrdown times; if dst_size is sequence, it represents the size for output image，and requires |dst_size[0] - src.width| <= 2，|dst_size[2] - src.height| <= 2，the size of sequence must be 2.
  - kernel_size: (*required when node["type"] is not pyrdown*) [scalar or sequence],must be odd,if scalar, the kernel will be [kernel_size, kernel_size];if sequence, the size of sequence must be 2.
  - sigma: (*optional*) [scalar or sequence] [default: 0 when type=gaussian or bilateral; when type=gaussian, default value is calculated using kernel_size],specifies sigma only when type=gaussian or bilateral or gabor.
  - theta: (*optional*) [scalar] [default : 0] specifies sigma only when type=gabor.
  - lambda: (*optional*) [scalar] [default : default value is calculated using kernel_size] specifies sigma only when type=gabor.
  - gamma: (*optional*) [scalar] [default : 0] specifies sigma only when type=gabor.
  - kernel: (*required when node["type"] is custom_sym or custom_asym*)

## image_gradient

图像梯度运算

```yaml
    - image_gradient:
        src: image  # input      
        dst: image  # output
        params: 
          type: sobel/scharr/... # gradient type
          kernel_size: digit # filter size
```
- src/dst: (*required*) [scalar].
- params: (*required*) [map].
  - type：(*required*) [scalar], currently only support: sobel, scharr.
  - kernel_size: (*required*) [scalar], scharr must use kernel size 3.

## morphology_op

图像形态学操作

```yaml
    - morphology_op:
        src: image  # input      
        dst: image  # output
        op: dilate/erode/open/close/gradient/tophat/blackhat # morphological operation type
        tag: abc # kernel_size or kernel_shape label
        kernel_size: XX, [XX, XX] # filter size
        kernel_shape: rect/ellipse/cross # type of structural element of morphological operation
```
- src/dst: (*required*) [scalar].
- op: (*required*) [scalar]. 
- tag: (*optional*) [scalar] [default : empty].
- kernel_size: (*optional*) [scalar or sequence] [default : [3, 3]].
- kernel_shape: (*optional*) [scalar] [default : rect].

## omni_morph
指定核类型和尺寸的图像形态学操作

```yaml
    - omni_morph:
        src: image  # input      
        dst: image  # output
        tag: abc    # params label 
        params: 
          ops: dilate/erode/close/gradient # morphological operation type
          shapes: rect/ellipse/cross # kernel type
          sizes: [[XX,XX]] ？ #kernel size
```
- src/dst: (*required*) [scalar].
- tag: (*optional*) [scalar] [default : empty].
- params: (*required*) [map].
  - ops: (*required*) [sequence] should be sequence but without check.
  - shapes: (*optional*) [sequence] [default : rect] should be sequence but without check.
  - sizes: (*required*) [sequence] should be two-dimensional sequence. 

## pixel_op

图像像素级操作

```yaml
    - pixel_op:
        src: image  # input
        src1: image  # input
        src2: image  # input 
        dst: image  # output
        mask: image # mask image
        op: not/abs/scaled_abs/offset,add/subtract/absdiff/and/or/xor
        params:
          alpha: digit
          beta: digit
          gamma: digit
```
- src: (*required when op is not/abs/scaled_abs/offset *) [scalar].
- src1/src2: (*required when op is add/subtract/absdiff/and/or/xor *) [scalar].
- dst: (*required*) [scalar].
- mask: (*optional*) [scalar] [default: NULL], mask image should be single channel 8-bit image.
- op: (*required*) [scalar]. 
- params: (*optional*) [map] 
  - alpha: (*optional*) [scalar] [default: 1.0]
  - beta: (*optional*) [scalar] [default: 1.0]
  - gamma: (*optional*) [scalar] [default: 0.0]

## convex_contour

图像轮廓的多边形凸包绘制

```yaml
    - convex_contour:
        src: image  # input
        dst: image  # output
```
- src/dst: (*required*) [scalar], src must be grayscale image .

## convexity_detect

凸包缺陷检测

```yaml
    - convexity_detect:
        src: image  # input
        def_img: image 
        save_defect: digit
        def_src: image
```

- src: (*required*) [scalar].
- def_img: (*optional*) [scalar]
- save_defect: (*optional*) [scalar] [default: empty].
- def_src: (*optional*) [scalar] [default: NULL].

## get_L

将图像从 RGB 色彩空间转换到 CIE Lab 色彩空间，并提取 L* 分量。

```yaml
    - get_L:
        src: image  # input
        dst: image  # output
```
- src/dst: (*required*) [scalar].

## dilate_circle

使用直接绘制圆的方式，替代使用圆形卷积核dilate，从而提高效率

```yaml
    - dilate_circle:
        src: image  # input
        dst: image  # output
        kernel_size: digit 
        tag: abc # kernel_size label
```
- src/dst: (*required*) [scalar]，src image must be binary image.
- kernel_size：(*optional*) [scalar or sequence] [default: 0], kernel_size is perferred to be an odd integer, if sequence,should kernel_size[0] == kernel_size[1].
- tag: (*optional*) [scalar] [default : empty].

## rotate_image

旋转图像

```yaml
    - rotate_image:
        src: image  # input
        dst: image  # output
        tag: abc # degreename label
        degree: 90/180/270/-90 # rotation degree
```

- src/dst: (*required*) [scalar].
- tag: (*optional*) [scalar] [default : empty].
- degree: (*required*) [scalar]  

## clean_salt

用于消除椒盐噪声

```yaml
    - clean_salt:
        src: image  # input
        dst: image  # output
        tag: abc # min_area label
        min_area: digit # 
```
- src/dst: (*required*) [scalar],src image must be binary image.
- tag: (*optional*) [scalar] [default : empty].
- min_area: (*optional*) [scalar] [default : 0],prefer min_area  > 0.

## fill_holes

填补图像空洞

```yaml
    - fill_holes:
        src: image  # input
        dst: image  # output
        tag: abc # max_area label
        max_area: digit # 
```
- src/dst: (*required*) [scalar],src image must be binary image.
- tag: (*optional*) [scalar] [default : empty].
- max_area: (*optional*) [scalar] [default : 0], prefer max_area > 0.

## crop_image

图片裁剪

```yaml
    - crop_image:
        src: image  # input
        dst: image  # output
        mode: THRESH_OTSU/THRESH_TRIANGLE # threshold selection method for image binarization
        roi: [XX,XXX,XX,XX] # clipping region
        dst_size: [XX,XX] # output image size
```
- src/dst: (*required*) [scalar].
- mode: (*optional*) [scalar] [default: triangle], currently support ostu/triangle.
- roi: (*optional*) [sequence] [default : empty] should be less than the length and width of the src image.
- dst_size: (*optional*) [sequence] [default : [src.cols, src.rows]] should be less than the length and width of the src image.

## extract_objects

提取前景目标

```yaml
    - extract_objects:
        bgr_src: image       # input
        bin: image           # input
        dst: [ch0, ch1, ch2] # output
        xywh:
          - [0.000, 0.2, 0.333, 0.6]
          - [0.333, 0.2, 0.333, 0.6]
          - [0.667, 0.2, 0.333, 0.6]
        # rois:
        #   - [x1, y1, x2, y2]
        #   - [x1, y1, x2, y2]
        #   - [x1, y1, x2, y2]
        margin: 5  # [5, 5, 10, 10] # [top, bottom, left, right]
```
|         | required? | description                                                  | format                                              |
| ------- | --------- | ------------------------------------------------------------ | --------------------------------------------------- |
| bgr_src | ✅         | 用于被裁切的三通道原图                                       | scalar                                              |
| bin     | ✅         | 前景的二值化图像                                             | scalar                                              |
| dst     | ✅         | 用于存放裁切的结果                                           | sequence                                            |
| xywh    | ⚠️         | 和`rois`至少要有一个存在，优先级高<br />x: roi左上角x坐标的相对值 (0.0~1.0)<br />y: roi左上角y坐标的相对值 (0.0~1.0)<br />w: roi总宽度的相对值 (0.0~1.0)<br />h: roi总高度的相对值 (0.0~1.0) | - [x, y, w, h]<br />...<br />- [x, y, w, h]         |
| rois    | ⚠️         | 和`xywh`至少要有一个存在，优先级低<br />x1: roi左上角点x坐标的整数绝对值<br />y1: roi左上角点y坐标的整数绝对值<br />x2: roi右下角点x坐标的整数绝对值<br />y2: roi右下角点y坐标的整数绝对值 | - [x1, y1, x2, y2]<br />...<br />- [x1, y1, x2, y2] |
| margin  |           | 可以是整数scalar，此时上下左右margin相同<br />也可以是整数sequence，顺序为 [top, btm, left, right] | scalar or sequence                                  |

```{note}
`xywh` 在 3.9.7 版本开始引入
```

```{important}
当 arguments 中包含 --crop 时，如果 `extract_objects` 和 `capsule_detect_new` 同时出现，会造成每个胶囊裁切两次。TODO：暂时将其保存为同名文件解决！
```

```{important}
2025.12.08 (3.11.7)：暂不支持从新版本胶囊检算法中读取 roi，因此新版深度部署应采用 predict
```

## warp

对图像的部分区域应用 warpAffine

```yaml
    - warp:
        src: image
        dst: image_dst
        params:
          dst_size: [1024, 480]
          src_rrect:
            - [270, 290, 480, 224, -45.0]   # tl
            - [1682, 276, 480, 224, 45.0]   # tr
            - [270, 1672, 480, 224, -135.0] # bl
            - [1676, 1665, 480, 224, 135.0] # br
          # src_pts:
          #   - [[x1, y1], [x2, y2], [x3, y3]]
          dst_rect:
            - [0, 0, 480, 224]
            - [544, 0, 480, 224]
            - [0, 256, 480, 224]
            - [544, 256, 480, 224]
          # dst_pts:
          #   - [[x1', y1'], [x2', y2'], [x3', y3']]
```

|           | required? | description                        | format                                   |
| --------- | --------- | ---------------------------------- | ---------------------------------------- |
| dst_size  | ✅         | The size of dst image              | [w, h]                                   |
| src_rrect | ✅         | The list of cv::RotatedRect on src | [x, y, w, h, ɵ]                          |
| src_pts   | ✅         | The list of points on src          | [[x1, y1], [x2, y2], [x3, y3]] (size==3) |
| dst_rect  | ✅         | The list of Rect on dst            | [x, y, w, h]                             |
| dst_pts   | ✅         | The list of points(size:3) on dst  | [[x1, y1], [x2, y2], [x3, y3]] (size==3) |

## background_subtract

基于背景减法的运动前景分割，用于从图像序列中提取运动前景目标。该算法通过建立背景模型，将当前帧与背景模型进行比较，检测出前景运动物体。

```yaml
    - background_subtract:
        src: image            # input, should be 8-bit
        dst: fg_mask          # output foreground, 8-bit binary
        params:
          type: MOG2          # algo types, support: [MOG2, KNN]
          history: 500        # last N frames that affect background model
          var_threshold: 20   # variance threshold for background model
          n_mixtures: 2       # number of Gaussian components in the background model
          learning_rates: [1.0, 0.95, 0.8, 0.6, 0.4, 0.25, 0.135, 0.065, 0.03, 0.01] 
          detect_shadows: false     # shadow detection
          min_learning_rate: 0.001  # the stable learning rate after learning_rates
          pre_learn_datas:          # optional. If set, will pre-learn from with these datas
            - D:/image_data/v-counter/1/0000.bmp
```

| 参数名 | 类型 | 取值范围 | 默认值 | 描述 |
|--------|------|----------|--------|------|
| **type** | string | [MOG2, KNN] | MOG2 | 背景建模算法类型 |
| **history** | int | [1, 10000] | 500 | 用于训练背景模型的历史帧数，值越大背景更新越慢 |
| **var_threshold** | float | [1, 1000] | 16.0 | 方差阈值，用于像素分类为前景/背景，值越小检测越敏感 |
| **n_mixtures** | int | [1, 5] | 2 | 高斯混合模型中的高斯分量数量 |
| **learning_rates** | array | [0.0, 1.0] | [1.0] | 初始学习率序列（假定刚开始的时候通常没有运动目标） |
| **min_learning_rate** | float | [0.0, 1.0] | 0.001 | 初始学习率之后的稳定学习率 |
| **pre_learn_datas** | array | - | [] | 预训练图像路径列表，用于初始化背景模型 |
| **detect_shadows** | bool | - | false | 是否检测阴影 |

- 在最初始的N帧(N==learning_rates.size)中，模型会根据 learning_rates 对每一帧进行学习。
- 学习完成后，模型会根据 min_learning_rate 进行稳定学习。
- 如果存在 pre_learn_datas, 则 learning_rates 会先被消耗


## distance_transform

计算图像中每个像素到最近零像素的距离，生成距离变换图。可用于形态学分析、骨架提取、粘连轮廓分割等

```yaml
    - distance_transform:
        src: binary_mask   # 输入图像，应为8位单通道二值图像
        dst: distance_map  # 输出图像，8位单通道 (已归一化到0-255)   
        params:
          type: DIST_L2    # 距离类型，支持: [DIST_L1, DIST_L2, DIST_C]
          ksize: [5, 5]    # 掩膜大小，影响计算精度
```

```{important}
输出的map已经根据minmax归一化到0-255
```

| 参数名 | 类型 | 取值范围 | 默认值 | 描述 |
|--------|------|----------|--------|------|
| **type** | string | [DIST_L1, DIST_L2, DIST_C] | DIST_L2 | 距离计算类型 |
| **ksize** | array/int | [3, 5, 0] | [3, 3] | 距离变换掩膜尺寸 |

**距离类型说明**
- **DIST_L1**: 曼哈顿距离 (|x1-x2| + |y1-y2|)
- **DIST_L2**: 欧几里得距离 (√((x1-x2)² + (y1-y2)²))
- **DIST_C**: 切比雪夫距离 (max(|x1-x2|, |y1-y2|))

**注意事项**
- 当 type 为`DIST_C`或`DIST_L1`时，ksize强制为3 (因为更大也不会提升性能)
- 当 type 为`DIST_L2`时，ksize 越大越精确
- 当 ksize:
    - width == 3 时，maskSize 取 cv::DIST_MASK_3
    - width == 5 时，maskSize 取 cv::DIST_MASK_5
    - 其他情况，maskSize 取 cv::DIST_MASK_PRECISE


## count

用于提取 mask 中的前景目标并计数（报告缺陷）

```yaml
# conf_inspect.yaml
    - count:
        src: mask           # 输入图像, 8-bit binary
        def_src: image
        def_img: count_def
        params:
          rois:
            - [148, 64, 267, 640]
            - [518, 64, 289, 640]
            - [872, 64, 290, 640]
            - [1260, 64, 261, 640]
          idxs: [0, 1, 2, 3] # 每个roi对应的通道索引
          defname: "your-custom-name"
```

```yaml
# detectors.yaml
count_detector:
  use: 1
  parameters:  # 与 infer_detector 单个class相同
    area: [1000, 9999999]
    shortside: [12, 9999]
    longside: [20, 9999]
    dist2edge_x: [0.0, 1.0]
    dist2edge_y: [0.0, 1.0]
```

```yaml
# params.yaml
tablet:
  num: 4  # 提前定义好通道数，以正确初始化 m_result_ 
```

- flow 中支持 tag
- detector 中的格式与 infer_detector 中的单个class内容相同


## chaos

用于：
- 模拟耗时
- 生成fake结果
  - 如果结果为 defect，会随机的绘制一条线、一个圆和一个矩形

```yaml
    - chaos:
        src: image
        duration: 1 # [1, 2]
        result:
          - { id: 0, type: NA@ }
          - { id: 1, type: NA@ }
```

- `duration`:
  - 必填项 ⚠️
  - 模拟耗时时长，单位：ms
    - Scalar 格式：固定耗时
    - Seq 格式：随机耗时，在 `[min, max]` 按正态分布取值
- `result`:
  - 选填项 ✅
  - 与正常 result 格式相同
  - 若存在，则会直接覆盖 `m_result_`
  - 覆盖时为直接赋值，不受 `missing_return_NG` 等配置的影响
  - 每个元素为一个字典：
    - `id`: 和数组 id 对应
    - `type`: 除 "Good" 外应以 @ 结尾
- `src`:
  - 选填项 ✅
  - 当结果有 defect 时：
    - 若`src`存在，则作为绘制的原图
    - 若不存在，则使用 640x480 的黑图

## result_remap

用于将结果映射为新的结果
- 在踢废测试中较为实用

```yaml
    - result_remap:
        Defect_A: Defect_B
        Defect_C: Defect_D
```

将结果 `m_result_` 中的所有 "Defect_A" 替换为 "Defect_B"

```{note}
所有结果，其逗号后面的 description 会被舍弃
```

```{warning}
将其他结果替换为 "Good" 时应谨慎使用：后台只接受 "Good"，不接受 "Good@"
```

### NA 通道打叉（可选）

当 remap 产生 NA 通道时（例如 `Good: NA`），可在缺陷图上为这些通道绘制红色 X 标记。
若当前没有任何命令生成过缺陷图，则从 `def_src` 拷贝一张作为画布。
这样"全部通道均无检出"的帧也能保证下游取到缺陷图。

```yaml
    - result_remap:
        inner_capsule_OK: Good
        Good: NA
        def_src: image          # 无缺陷图时的拷贝源
        def_img: image_defect   # 缺陷图名称，应与 predict 的 def_img 一致
        channel_rois:           # 下标即通道号，每通道一个 [x, y, w, h]
          - [0, 0, 171, 896]
          - [171, 0, 171, 896]
```

- `channel_rois` 即功能开关：不配置时行为与之前完全一致
- `channel_rois` 必须与 `def_src`、`def_img` 同时配置，否则初始化失败
- 只为本次 remap **新产生**的 NA 通道打叉；前序命令已判定的 NA 通道不会重复打叉。NA 判定使用 `SingleResult::NA()` 谓词（`No Capsule` / `No_Tablet` / `pack missing` / `NA` 前缀）
- `channel_rois` 数量少于通道数时，越界的通道仅告警并跳过标记
- 已有缺陷图时直接在原图上补画，不会覆盖已有标注

## auto_presence_check_CIM

3.11.10 引入，针对胶囊背光检图片：
- 判断每个通道的有无
- 无需配置，兼容各种情况
- 有胶囊：结果为 `Good` 绘制绿色框
- 无胶囊：结果为 `NA` 绘制红色框

```{important}
对以下情况判断不准: 1. 透明空胶囊壳 2. 胶囊位置偏移>50%
```

```yaml
    - auto_presence_check_CIM:
        src: image       # 必填
        num_channels: 6  # 必填
```

- `src` 输入图像
  - 应为背光检图像
  - 可以是单通道灰度图或三通道彩色图
  - 将作为缺陷绘制的原图
    - 方框内部为平均灰度值
- `num_channels` 实际通道数
  - 会根据此值 resize `m_result_`

```
[Channel Position]
    |
    +-> Crop ROI
    +-> Reduce (1-row)
    +-> Mean Blur
    +-> Threshold
    +-> Morph Open
    +-> Find Segments (consecutive 255)
    |
< Enough Found? >--(No)--> [Fail]
    |
  (Yes)
    v
[Presence Judge]
    |
    +-> Pick Top N Segments
    +-> Window Width = Max Segment
    +-> Generate Anchors (segment midpoint)
    +-> Generate Sample Boxes
    +-> Check Mean Gray
    |
    v
< Presence? >
```

## validate_detection_box

针对深度推理结果中的某个 label，检查其位置和大小, 通常放在 `predict` 等命令之后

1. **数量验证**：检查检测到的目标数量是否符合条件（等于/大于等于/小于等于/范围等）
2. **位置验证**：检查目标中心点是否在指定范围内（x, y坐标）
3. **尺寸验证**：检查目标框的宽高是否在指定范围内

```yaml
    - validate_detection_box:
        input: [detection_1, detection_2, detection_3]
        channel_idx: [0, 1, 2]
        target_label: capsule
        valid_num:
          ge: 1        # 至少检测到一个目标
        sort_by: x
        def_src: source_image
        def_img: defect_canvas
```

| 参数 | 类型 | 必填 | 说明 |
|------|------|------|------|
| input | scalar / sequence | ✅ | 输入的推理结果名称。支持单个字符串或字符串数组 |
| channel_idx | int / sequence | ✅ | 结果通道索引，对应 m_result_ 的位置。支持单个整数或整数数组 |
| target_label | scalar | ✅ | 要检测的目标类别名称 |
| def_src | scalar | ✅ | 缺陷画布的底图源图像 |
| def_img | scalar | - | 缺陷画布输出名称 [default: $$DEFECT_DETECTION_BOX] |
| which_detector | scalar | - | 使用的检测器配置名称 [default: detection_box_validator]。若不提供，则跳过位置/尺寸验证 |
| valid_num | int / map | - | 目标数量验证条件 [default: 无，不验证数量] |
| sort_by | scalar | - | 目标排序方式：x（按x坐标）/ y（按y坐标）[default: x] |

### valid_num 格式

支持多种判断逻辑：

```yaml
valid_num: 5 # 等于（向后兼容）
valid_num:
  eq: 5 # 等于
  ge: 2 # 大于等于
  le: 10 # 小于等于
  gt: 1 # 大于
  lt: 5 # 小于
  range: [2, 5] # 范围 [min, max]
```

### detection_box_validator 标准格式

```yaml	
# detectors.yaml
detection_box_validator:
  parameters:   # 示例为 Map 格式
    min_x:      # center_x 的 min 
      val: 0    # int
    max_x:      # center_x 的 max
      val: 1000 # int
    min_y:      # center_y 的 min 
      val: 0    # int
    max_y:      # center_y 的 max
      val: 1000 # int
    min_width:  # detection_box 的 min width
      val: 10   # int
    max_width:  # detection_box 的 max width
      val: 100  # int
    min_height: # detection_box 的 min height
      val: 10   # int
    max_height: # detection_box 的 max height
      val: 100  # int
```

### 缺陷条件&结果

| 条件                                         | 缺陷结果       |
| -------------------------------------------- | -------------- |
| 数量不满足 valid_num 条件                       | Invalid_Num    |
| center_x < min_x *or*<br />center_x > max_x       | Invalid_X      |
| center_y < min_y *or*<br />center_y > max_y       | Invalid_Y      |
| width < min_width *or*<br />width > max_width     | Invalid_Width  |
| height < min_height *or*<br />height > max_height | Invalid_Height |

### 注意事项

1. **input 和 channel_idx 数量必须匹配**：当使用数组形式时，两个数组长度必须一致
2. **standard 可选**：若不提供 standard，则只验证目标数量，不检查位置和尺寸

## decode_bitmask

用于将`predict`或`async_infer_fetch`生成的bitmask

解码成针对每个class的单独mask

```yaml
    - predict:
        bitmask: mask_output

    - decode_bitmask:
        src: mask_output
        class_mask:
          0: capsule_mask
          1: cap_mask
          2: body_mask
```

```{note}
aczn-algo 3.12.0 引入
```

## tally

统计推理结果中的 class 命中次数，作为证据写入 `SingleResult::tally`；不修改 `type`，也不绘制缺陷。

```yaml
    - tally:
        input: [text0, text1]   # required, InferObject 名称列表
        idxs: [0, 0]            # optional, 默认 [0, 1, ...]，长度须与 input 一致
        keys: [text]            # optional, 配置后只统计列出的 key 并预填 0
```

- `input`: (*required*) [sequence] 每个 slice 的 `InferObject` 名称。
- `idxs`: (*optional*) [sequence] 每个输入对应的结果通道；同一个通道可重复，命中数累加。
- `keys`: (*optional*) [sequence] 不配置时为 count-all 模式，统计所有非空 class 名；配置后只统计列出的 key，并为每个被引用且非 NA 的通道预填 `0`。

```{important}
- 被计数的 class 必须在 `predict` 中配置为非缺陷（`defect_policy: none` 或 `{text: false}`），否则不会进入 `InferObject::m_outputs`。
- `tally` 统计的是经过 `infer_detector` 过滤后的结果。
- NA 通道不会产生 `tally`。
```

```yaml
# 输出示例
- id: 0
  type: Good
  tally: {text: 2}
- id: 1
  type: "No Capsule"
  # 无 tally
```

完整用法见 [Tally / Tally Vote 命令](../deeplearning/tally-command-tutorial.md)。

## tally_vote

无图 flow 命令：读取后台按 `[channel][shot]` 拼好的多拍结果，对每个 `tally` key 统计「出现过命中的拍数」，按规则生成最终裁决。

```yaml
    - tally_vote:
        rules:
          - key: text
            valid_num: {ge: 1}   # 通过条件：至少 1 拍看到 text
            defect: No_Text      # 条件不满足时追加
```

```yaml
# params.yaml
tally_vote:
  num_channels: 6
```

- `rules`: (*required*) [sequence] 非空规则列表；每条规则必须包含 `key`、`valid_num`、`defect`，`key` 不能重复。
- `valid_num`: (*required*) [map] 单比较符的通过条件：`eq` / `ge` / `gt` / `le` / `lt` / `range: [min, max]`。
- `defect`: (*required*) [scalar] 条件不满足时追加到 `type` 的缺陷名。
- `tally_vote.num_channels`: (*required* for multi-channel) 决定 `m_result_` 的通道数，必须等于输入通道数。

```{note}
- 输入必须通过 `Execute(const YAML::Node&)` 传入，形状为 `[channel][shot]`。
- NA shot 不参与投票；整通道全 NA 时原样输出 NA。自 aczn-algo 3.17.12 起，常规 flow 的 NG 不影响投票。
- 一拍对一个 key 最多贡献 1 票，`tally` 的数值大小被忽略。
- 输出只保留 `id / type`，不包含 `tally`。
- 无图 flow 的缺陷图需调用 `GetDefectImage(defects, tag, true)`。
- 复用 processor 时，每次 `Execute()` 前先调用 `cleandata()`。
```

完整的数据格式、投票顺序和对接示例见 [Tally / Tally Vote 命令](../deeplearning/tally-command-tutorial.md)。