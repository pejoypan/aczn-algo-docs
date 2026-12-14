# 多工位 / 多曝光结果融合判定（Recipe 改造指南）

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

下文以 `pattern` 表示目标类别。

```mermaid
%%{init: {"flowchart": {"rankSpacing": 26, "padding": 8, "wrappingWidth": 320, "subGraphTitleMargin": {"top": 2, "bottom": 20}}}}%%
flowchart TB
    subgraph inspect["常规检测流程（以 3 拍为例）"]
        P["predict 识别 pattern -> 不判 NG"]
        P --> T["tally 将检出数量写入单拍结果"]
        T --> A["第 1 拍<br/>pattern: 2"]
        T --> B["第 2 拍<br/>pattern: 0"]
        T --> C["第 3 拍<br/>pattern: 1"]
    end

    A & B & C --> D["后台汇总同一产品的各拍结果 [2, 0, 1]"]

    subgraph vote["融合判定流程"]
        direction TB
        E["tally_vote 按命中拍数判定<br/>第 1、3 拍命中，共 2 拍"]
        E --> F["要求至少 1 拍命中<br/>通过"]
        E --> G["要求恰好 1 拍命中<br/>未通过"]
    end
    D --> vote

    style inspect fill:#f7faff,stroke:#91afd1,color:#143760
    style vote fill:#f7fafc,stroke:#8a9db2,color:#182e45
    classDef shot fill:#eaf3ff,stroke:#3973b5,color:#143760
    classDef stage fill:#f1f5f9,stroke:#52677e,color:#182e45
    classDef pass fill:#e1f6ed,stroke:#258362,color:#10543c
    classDef fail fill:#ffede8,stroke:#bf5340,color:#822f20
    class A,B,C shot
    class P,T,D,E stage
    class F pass
    class G fail
    linkStyle default stroke:#627994,stroke-width:2px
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

在 [`tally_vote` 命令](tally-vote-flow) 中配置判定规则。以下配置对应第 2 节中“恰好 1 拍命中”的通过条件。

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
