# Multi-Shot Fusion Guideline

```{rubric} 多工位 / 多曝光结果融合判定（Recipe 改造指南）
```

适用于 `aczn-algo` 3.17.12 及以上版本。

```{note}
本文将一个工位或一次曝光提供的一份检测结果统称为**一拍**（shot）。某一拍检出了目标特征，就称该拍**命中**。
```

## 1. 适用范围

单拍不足以判定产品是否合格，必需汇总同一产品的多次检测结果，按目标特征的命中拍数判定 OK 或 NG。

| 通过条件 | 应用示例 |
| --- | --- |
| 至少 1 拍命中 | 空胶囊印字检测，只需在一次曝光中看到印字 |
| 恰好 1 拍命中 | 药片正反面检测，要求仅一面有孔 |
| 命中拍数低于指定阈值 | 空胶囊褶皱（`wrinkle`）检测，允许局部褶皱，阈值为 3 拍 |

## 2. 工作原理

以目标类别 `pattern` 为例。常规检测流程记录每拍的检出数量，单拍检出 `pattern` 不会直接触发 NG。后台汇总同一产品的各拍结果，交给融合判定流程。

```mermaid
sequenceDiagram
    accTitle: 多拍检测与融合时序
    participant Inspect as 常规检测流程
    participant Backend as 后台
    participant Vote as 融合判定流程

    loop 每一拍
        Note over Inspect: predict 检测目标<br/>非 NG 写入 outputs
        Note over Inspect: tally 记录数量
        Inspect->>Backend: 上报单拍结果和计数
    end

    Note over Backend: 按产品汇总各拍结果
    Backend->>Vote: 传入各拍结果
    Note over Vote: tally_vote统计命中拍数<br/>按 valid_num 判定
    Vote-->>Backend: 返回融合结果

    opt NG 且需要缺陷图
        Backend->>Vote: GetDefectImage(defects, tag, true)
        Vote-->>Backend: 返回合成缺陷占位图
    end
```

## 3. 改造 Recipe

### 3.1 训练并部署模型

使用深度学习模型识别 `pattern`。

- **已有模型和数据集**时，在原数据集中标注所有 `pattern`，然后重新训练模型。
- **从头训练模型**时，收集包含和不包含 `pattern` 的样本，完成标注后训练模型。

训练完成后，按常规流程部署或更新模型。

```{note}
如果各工位使用不同的模型，请分别标注和训练，并为同一目标特征使用相同的类别名。
```

### 3.2 修改常规检测流程

打开每个参与融合的拍对应的常规检测流程文件（文件名见 §3.4），在 `flow.commands` 中找到识别 `pattern` 的 `predict` 命令。

1. 在 `predict` 的 [`defect_policy`](predict-defect-policy) 中将 `pattern` 设为 `false`，使单拍检出 `pattern` 时不会直接判为 NG。保留其他类别的原有策略。
2. 在 `predict` 的 [`outputs`](predict-outputs) 指定输出对象，如 `outputs: [pred_0]`，使该 slice 通过过滤的非缺陷预测存入流程内的对象 `pred_0`。若已有 `outputs`，直接复用对应的对象名。
3. 在 `predict` 之后添加 [`tally` 命令](tally-command)。
   1. 用 `input: [pred_0]` 读取上一步的对象
   2. 用 `idxs: [0]` 将计数写入通道 0
   3. 用 `keys: [pattern]` 指定要统计的类别。


```{note}
使用[异步推理](predict-async) `async_infer_submit` / `async_infer_fetch` 时同理，`tally` 需放在 `async_infer_fetch` 之后。
```

以下是单通道、单个 slice 的 `flow.commands` 示例片段。多个 slice 时，按 slice 顺序为每个输出对象命名

```yaml
- predict:
    INTERNAL_ENGINE_KEY: 8
    model: modelname
    src: [image]
    slices:
      - [x, y, w, h]
    idxs: [0]
    outputs: [pred_0]
    defect_policy:
      pattern: false
    def_src: image
    def_img: image_defect

- tally:
    INTERNAL_ENGINE_KEY: 9
    input: [pred_0]  # 与 predict 的 outputs 一致
    idxs: [0]        # 与 predict 的 idxs 一致
    keys: [pattern]  # 参与融合判定的类别名
```

此时单拍将输出如下结果：

| 检测情况 | 输出 |
| --- | --- |
| OK，检出 1 个 `pattern` | `- {id: 0, type: Good, tally: {pattern: 1}}` |
| OK，未检出 `pattern` | `- {id: 0, type: Good, tally: {pattern: 0}}` |
| NA | `- {id: 0, type: NA@}` |
| NG，检出其他缺陷和 1 个 `pattern` | `- {id: 0, type: Other_Defect@, tally: {pattern: 1}}` |

### 3.3 新增融合判定流程

在 [`tally_vote` 命令](tally-vote-flow) 中配置判定规则。

```yaml
init:
  mode: inspect
  test_mode: 0
  missing_return_ng: 1
  can_judge_NA: false
flow:
  commands:
    - tally_vote:
        INTERNAL_ENGINE_KEY: 0
        rules:
          - key: pattern         # 参与融合判定的类别名
            valid_num: {ge: 1}   # 算OK的规则
            defect: No_Pattern   # NG时的缺陷名
```

```{important}
`valid_num` 指定的是**算OK的条件**。例如，要求至少 1 拍命中时，填写 `{ge: 1}`。
```

### 3.4 各机型的配置文件

后台调用融合判定流程时，需同时加载对应的流程文件、检测器配置和参数文件。各机型的文件命名约定如下。

| 机型 | 修改常规检测流程 | 新增融合判定流程 | 检测器与参数文件 |
| --- | --- | --- | --- |
| CIM | `conf_inspect.yaml` | `conf_inspect-vote.yaml` | 复用 `detectors0.yaml`<br>复用 `params<cam-id>.yaml` |
| ECIM | `conf_inspect.yaml`<br>`conf_inspect-e#.yaml` | `conf_inspect-vote.yaml` | 复用 `detectors0.yaml`<br>复用 `params<cam-id>.yaml` |
| TCIM（三工位） | `conf_inspect_0.yaml`<br>`conf_inspect_1.yaml`<br>`conf_inspect_2.yaml` | `conf_inspect_3.yaml` | 新增 `detectors#3.yaml`<br>新增 `params<cam-id>3.yaml` |

以两通道、三工位的 TCIM 为例，

`detectors#3.yaml` （只需包含一个空映射）：

```yaml
{}
```

`params03.yaml` 、 `params13.yaml` ：

```yaml
tally_vote:
  num_channels: 1
```

## 4. 用 inspect_app 和 vote_app 做本地离线测试

本地测试时：

- 用 `inspect_app` 逐拍检测，在本地将结果按通道分组
- 用 `vote_app` 执行融合判定。
- 只想验证判定规则时，可直接使用 §4.2 的示例输入，跳过图片检测。

下面以三工位 TCIM 的 **0 号相机、单通道**为例，并假设文件都已准备好

### 4.1 逐拍检测同一产品

选取**同一片药片**依次经过工位 0、1、2 时的图片。每拍使用对应工位的流程、参数和检测器文件，分别用 `-r` 指定结果文件，避免覆盖前一拍。请按实际 Recipe 替换文件名。

```powershell
inspect_app.exe -c conf_inspect_0.yaml -p params00.yaml -d "detectors#0.yaml" -i AC_0_c0_s0_e0_OK_1.bmp -r shot0.yaml
inspect_app.exe -c conf_inspect_1.yaml -p params01.yaml -d "detectors#1.yaml" -i AC_0_c0_s0_e1_OK_1.bmp -r shot1.yaml
inspect_app.exe -c conf_inspect_2.yaml -p params02.yaml -d "detectors#2.yaml" -i AC_0_c0_s0_e2_OK_1.bmp -r shot2.yaml
```

`inspect_app` 以图片名 stem 为键，列出该图各通道的结果。假设只有工位 1 检出 `pattern`，三个文件的内容分别如下。

```yaml
# shot0.yaml
AC_0_c0_s0_e0_OK_1:
  - {id: 0, type: Good, tally: {pattern: 0}}

# shot1.yaml
AC_0_c0_s0_e1_OK_1:
  - {id: 0, type: Good, tally: {pattern: 1}}

# shot2.yaml
AC_0_c0_s0_e2_OK_1:
  - {id: 0, type: Good, tally: {pattern: 0}}
```

先检查每个非 NA 通道是否都有 `tally.pattern`。

如果已知命中的图片也始终为 `0`，请核对 §3.2 的输出对象名、类别名和检测器过滤条件。

### 4.2 按通道整理 vote-input.yaml

`vote_app` 的 `--vote` 参数要求一个二维列表 `[通道][拍次]`。去掉各文件的图片名，将同一通道的结果按工位 0、1、2 的顺序排在一起，保存为 `vote-input.yaml`。

```yaml
- - {id: 0, type: Good, tally: {pattern: 0}}
  - {id: 0, type: Good, tally: {pattern: 1}}
  - {id: 0, type: Good, tally: {pattern: 0}}
```

- 若一次调用包含多个通道，按 `id` 从 0 开始，每个通道单独列一组。外层长度须与融合参数中的 `tally_vote.num_channels` 一致。

**自动分组**

使用 {download}`make_vote_inputs.py <multi-shot-fusion/make_vote_inputs.py>` （依赖 pyyaml）。

脚本按 `AC_###_c#_s###` 分组，按拍号 `N` 排序，再按通道 `id` 整理。

用 `-n` 指定每组的拍数。

```powershell
python make_vote_inputs.py -n 3 shot0.yaml shot1.yaml shot2.yaml
```

只有一组时生成 `vote-input.yaml`多组时每组生成一个 `vote-input-<组名>.yaml`。


### 4.3 执行融合并核对结果

```powershell
vote_app.exe -c conf_inspect_3.yaml -p params03.yaml -d "detectors#3.yaml" --vote vote-input.yaml -r vote-result.yaml
```


`vote_app` 的退出码:
- `0` 表示判定完成，OK 和 NG 都会返回 `0`
- `1` 表示参数、文件读写或初始化出错
- `2`表示判定流程拒绝输入，请检查列表层级、通道数、`id` 和拍数。执行失败时不要沿用上一次的结果文件。

融合结果只反映投票规则，不继承单拍的其他缺陷。若有有效拍但该通道所有拍都缺少 `tally`，流程会跳过投票并返回 `Good`。因此还要核对 §4.1 的单拍结果。

