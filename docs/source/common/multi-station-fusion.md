# 多工位与多曝光结果融合判定指南

当单个工位或单次曝光无法判定某项缺陷时，可改造现有 Recipe，综合多个工位或多次曝光的检测结果进行判定。

适用于 `aczn-algo` 3.17.12 及以上版本。

## 1. 适用场景

| 检测项目 | 判定要求 | NG 条件 |
| --- | --- | --- |
| 空胶囊印字 | 囊壳应有印字，单次曝光仅能看到局部 | 所有曝光均未检出印字 |
| 药片单侧打孔 | 仅一面有孔 | 两面都有孔或都无孔 |
| 空胶囊褶皱（`wrinkle`） | 仅将环绕囊壳一周的褶皱判为缺陷 | 至少 3 次曝光检出褶皱 |

## 2. 工作原理

下文以 `pattern` 表示需要融合判定的目标类别。

```{mermaid}
sequenceDiagram
    participant Inspect as 常规检测流程
    participant Backend as 后台
    participant Vote as 融合判定流程
    loop 各工位或各次曝光
        Inspect->>Inspect: predict 按 defect_policy 输出 pattern<br/>tally 统计检出数量
        Inspect->>Backend: 上报单拍结果及 pattern 计数
    end
    Backend->>Vote: 汇总并传入各拍结果
    Vote->>Vote: tally_vote 按 rules 判定
    Vote-->>Backend: 返回融合结果
    opt 需要缺陷图时
        Backend->>Vote: GetDefectImage(defects, tag, true)
        Vote-->>Backend: 返回合成缺陷占位图
    end
```

以单通道为例，若 6 次曝光均未检出 `pattern`，且规则要求至少检出 1 次，则融合结果如下。

```yaml
- {id: 0, type: "No_Pattern,hits=0/6,shots=000000@"}
```

## 3. 改造 Recipe

### 3.1 训练并部署模型

本方案使用深度学习模型识别 `pattern`。

- **已有模型和数据集**时，在原数据集中标注所有 `pattern`，然后重新训练模型。
- **从头训练模型**时，收集包含和不包含 `pattern` 的样本，完成标注后训练模型。

如果各工位使用不同的模型，请分别标注和训练，并统一类别名。训练完成后，按常规流程部署或更新模型。

### 3.2 修改常规检测流程

对所有参与融合判定的工位和曝光执行以下修改。

1. 在 `predict` 的 [`defect_policy`](predict-defect-policy) 中将 `pattern` 设为 `false`，避免单拍检出该特征时直接判为 NG。
2. 在 [`outputs`](predict-outputs) 中指定输出对象 `pred_0`。使用[异步推理](predict-async)时，在 `async_infer_submit` 中配置 `defect_policy`，在 `async_infer_fetch` 中配置 `outputs`。
3. 在推理结果输出后添加 [`tally` 命令](tally-command)，统计 `pattern` 的检出数量。

```{important}
如果 Recipe 已配置 `defect_policy` 或 `outputs`，请保留原有配置，仅补充本次改造所需的内容。
```

以下示例使用单通道、单个 slice：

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

在 [`tally_vote` 命令](tally-vote-flow) 中配置判定规则。以下示例要求至少有 1 次曝光检出 `pattern`，否则判为 `No_Pattern`。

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
            valid_num: {ge: 1}   # 通过条件
            defect: No_Pattern   # 未通过时的缺陷名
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
