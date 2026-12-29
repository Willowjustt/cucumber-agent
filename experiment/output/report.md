# 黄瓜病害视觉识别对照实验报告

> 生成时间：2026-11-02 08:31 UTC

## 1. 实验概述

- **样本数量**：191 张（全量测试集）
- **数据来源**：全部191张测试集
- **A组模型**：CrossLevel480_seed44（本地PyTorch推理）
- **B/C组模型**：deepseek-flash（DeepSeek视觉API）
- **B组输入**：图片 + 八类别定义
- **C组输入**：图片 + 八类别定义 + A组全部八类概率（标注可能不准确）
- **解析失败**：B组5次，C组3次

## 2. 结果汇总

| 组别 | 模型 | 准确率 | Macro-F1 | 正确数/总数 |
| --- | --- | --- | --- | --- |
| A | CrossLevel480 | 0.9215 | 0.9210 | 176/191 |
| B | deepseek-flash | 0.6545 | 0.6381 | 125/191 |
| C | deepseek-flash | 0.8953 | 0.9007 | 171/191 |

## 3. 各类别指标

### A组

| 类别 | Precision | Recall | F1 | TP | FP | FN |
| --- | --- | --- | --- | --- | --- | --- |
| Anthracnose | 0.9048 | 0.8261 | 0.8636 | 19 | 2 | 4 |
| Bacterial Wilt | 0.9167 | 0.9167 | 0.9167 | 22 | 2 | 2 |
| Belly Rot | 0.8889 | 1.0000 | 0.9412 | 24 | 3 | 0 |
| Downy Mildew | 0.9524 | 0.8333 | 0.8889 | 20 | 1 | 4 |
| Fresh Cucumber | 1.0000 | 0.9583 | 0.9787 | 23 | 0 | 1 |
| Fresh Leaf | 0.8519 | 0.9583 | 0.9020 | 23 | 4 | 1 |
| Gummy Stem Blight | 0.8846 | 0.9583 | 0.9200 | 23 | 3 | 1 |
| Pythium Fruit Rot | 1.0000 | 0.9167 | 0.9565 | 22 | 0 | 2 |

### B组

| 类别 | Precision | Recall | F1 | TP | FP | FN |
| --- | --- | --- | --- | --- | --- | --- |
| Anthracnose | 0.5000 | 0.2174 | 0.3030 | 5 | 5 | 18 |
| Bacterial Wilt | 1.0000 | 0.4583 | 0.6286 | 11 | 0 | 13 |
| Belly Rot | 0.9412 | 0.6667 | 0.7805 | 16 | 1 | 8 |
| Downy Mildew | 0.3194 | 0.9583 | 0.4792 | 23 | 49 | 1 |
| Fresh Cucumber | 0.9231 | 1.0000 | 0.9600 | 24 | 2 | 0 |
| Fresh Leaf | 0.8800 | 0.9167 | 0.8980 | 22 | 3 | 2 |
| Gummy Stem Blight | 0.5000 | 0.0417 | 0.0769 | 1 | 1 | 23 |
| Pythium Fruit Rot | 1.0000 | 0.9583 | 0.9787 | 23 | 0 | 1 |

### C组

| 类别 | Precision | Recall | F1 | TP | FP | FN |
| --- | --- | --- | --- | --- | --- | --- |
| Anthracnose | 0.9000 | 0.7826 | 0.8372 | 18 | 2 | 5 |
| Bacterial Wilt | 0.9545 | 0.8750 | 0.9130 | 21 | 1 | 3 |
| Belly Rot | 0.9231 | 1.0000 | 0.9600 | 24 | 2 | 0 |
| Downy Mildew | 0.7778 | 0.8750 | 0.8235 | 21 | 6 | 3 |
| Fresh Cucumber | 1.0000 | 1.0000 | 1.0000 | 24 | 0 | 0 |
| Fresh Leaf | 0.9231 | 1.0000 | 0.9600 | 24 | 2 | 0 |
| Gummy Stem Blight | 0.8095 | 0.7083 | 0.7556 | 17 | 4 | 7 |
| Pythium Fruit Rot | 1.0000 | 0.9167 | 0.9565 | 22 | 0 | 2 |

## 4. 混淆矩阵

### A组

| 真值 \ 预测 | Anthracnose | Bacterial Wilt | Belly Rot | Downy Mildew | Fresh Cucumber | Fresh Leaf | Gummy Stem Blight | Pythium Fruit Rot | __unclassified__ |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Anthracnose | 19 | 1 | 0 | 1 | 0 | 0 | 2 | 0 | 0 |
| Bacterial Wilt | 1 | 22 | 0 | 0 | 0 | 0 | 1 | 0 | 0 |
| Belly Rot | 0 | 0 | 24 | 0 | 0 | 0 | 0 | 0 | 0 |
| Downy Mildew | 1 | 0 | 0 | 20 | 0 | 3 | 0 | 0 | 0 |
| Fresh Cucumber | 0 | 0 | 1 | 0 | 23 | 0 | 0 | 0 | 0 |
| Fresh Leaf | 0 | 1 | 0 | 0 | 0 | 23 | 0 | 0 | 0 |
| Gummy Stem Blight | 0 | 0 | 0 | 0 | 0 | 1 | 23 | 0 | 0 |
| Pythium Fruit Rot | 0 | 0 | 2 | 0 | 0 | 0 | 0 | 22 | 0 |
| __unclassified__ | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |

### B组

| 真值 \ 预测 | Anthracnose | Bacterial Wilt | Belly Rot | Downy Mildew | Fresh Cucumber | Fresh Leaf | Gummy Stem Blight | Pythium Fruit Rot | __unclassified__ |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Anthracnose | 5 | 0 | 0 | 15 | 0 | 3 | 0 | 0 | 0 |
| Bacterial Wilt | 0 | 11 | 0 | 9 | 0 | 0 | 1 | 0 | 3 |
| Belly Rot | 4 | 0 | 16 | 0 | 2 | 0 | 0 | 0 | 2 |
| Downy Mildew | 1 | 0 | 0 | 23 | 0 | 0 | 0 | 0 | 0 |
| Fresh Cucumber | 0 | 0 | 0 | 0 | 24 | 0 | 0 | 0 | 0 |
| Fresh Leaf | 0 | 0 | 0 | 2 | 0 | 22 | 0 | 0 | 0 |
| Gummy Stem Blight | 0 | 0 | 0 | 23 | 0 | 0 | 1 | 0 | 0 |
| Pythium Fruit Rot | 0 | 0 | 1 | 0 | 0 | 0 | 0 | 23 | 0 |
| __unclassified__ | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |

### C组

| 真值 \ 预测 | Anthracnose | Bacterial Wilt | Belly Rot | Downy Mildew | Fresh Cucumber | Fresh Leaf | Gummy Stem Blight | Pythium Fruit Rot | __unclassified__ |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Anthracnose | 18 | 1 | 0 | 2 | 0 | 0 | 2 | 0 | 0 |
| Bacterial Wilt | 1 | 21 | 0 | 0 | 0 | 0 | 2 | 0 | 0 |
| Belly Rot | 0 | 0 | 24 | 0 | 0 | 0 | 0 | 0 | 0 |
| Downy Mildew | 1 | 0 | 0 | 21 | 0 | 2 | 0 | 0 | 0 |
| Fresh Cucumber | 0 | 0 | 0 | 0 | 24 | 0 | 0 | 0 | 0 |
| Fresh Leaf | 0 | 0 | 0 | 0 | 0 | 24 | 0 | 0 | 0 |
| Gummy Stem Blight | 0 | 0 | 0 | 4 | 0 | 0 | 17 | 0 | 3 |
| Pythium Fruit Rot | 0 | 0 | 2 | 0 | 0 | 0 | 0 | 22 | 0 |
| __unclassified__ | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |

## 5. 配对错误分析

| 分析项 | 数量 |
| --- | --- |
| A错B对（A错误但B正确） | 8 |
| A对B错（A正确但B错误） | 59 |
| C纠正A（A错误且C正确） | 3 |
| C错分新增（A正确但C给出错误分类） | 5 |
| C无有效结果新增（A正确但C解析失败） | 3 |
| C引入错误合计 | 8 |
| C端到端净纠错（纠正-引入） | -5 |

## 6. 耗时与Token用量

| 组别 | 总耗时(ms) | 平均耗时(ms) | 总Token |
| --- | --- | --- | --- |
| A（预处理+推理） | 20297.6 | 106.3 | - |
| A（纯前向） | 10334.8 | 54.1 | - |
| B（API请求） | 945937.0 | 4952.5 | 439805 |
| C（API请求） | 619865.0 | 3245.4 | 424302 |

- B+C 总Token：864107
- 预估费用：非高峰约 $0.1296，高峰约 $0.2592

## 7. 逐样本结果

| ID | 真值 | A预测 | A置信 | B预测 | B状态 | C预测 | C状态 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| S001 | Anthracnose | Downy Mildew | 0.8964 | Anthracnose | success | Downy Mildew | success |
| S002 | Anthracnose | Anthracnose | 0.7267 | Anthracnose | success | Anthracnose | success |
| S003 | Anthracnose | Anthracnose | 0.5311 | Downy Mildew | success | Anthracnose | success |
| S004 | Anthracnose | Anthracnose | 0.9998 | Downy Mildew | success | Anthracnose | success |
| S005 | Anthracnose | Anthracnose | 0.6990 | Anthracnose | success | Anthracnose | success |
| S006 | Anthracnose | Anthracnose | 0.9960 | Downy Mildew | success | Anthracnose | success |
| S007 | Anthracnose | Anthracnose | 0.9988 | Anthracnose | success | Anthracnose | success |
| S008 | Anthracnose | Anthracnose | 0.9971 | Downy Mildew | success | Anthracnose | success |
| S009 | Anthracnose | Bacterial Wilt | 0.9983 | Downy Mildew | success | Bacterial Wilt | success |
| S010 | Anthracnose | Gummy Stem Blight | 0.6612 | Downy Mildew | success | Gummy Stem Blight | success |
| S011 | Anthracnose | Anthracnose | 0.5536 | Downy Mildew | success | Anthracnose | success |
| S012 | Anthracnose | Anthracnose | 1.0000 | Downy Mildew | success | Downy Mildew | success |
| S013 | Anthracnose | Gummy Stem Blight | 0.8440 | Downy Mildew | success | Gummy Stem Blight | success |
| S014 | Anthracnose | Anthracnose | 0.9999 | Downy Mildew | success | Anthracnose | success |
| S015 | Anthracnose | Anthracnose | 1.0000 | Downy Mildew | success | Anthracnose | success |
| S016 | Anthracnose | Anthracnose | 0.9978 | Anthracnose | success | Anthracnose | success |
| S017 | Anthracnose | Anthracnose | 0.9911 | Downy Mildew | success | Anthracnose | success |
| S018 | Anthracnose | Anthracnose | 0.9880 | Downy Mildew | success | Anthracnose | success |
| S019 | Anthracnose | Anthracnose | 0.5200 | Fresh Leaf | success | Anthracnose | success |
| S020 | Anthracnose | Anthracnose | 0.9845 | Fresh Leaf | success | Anthracnose | success |
| S021 | Anthracnose | Anthracnose | 0.9910 | Downy Mildew | success | Anthracnose | success |
| S022 | Anthracnose | Anthracnose | 0.7153 | Fresh Leaf | success | Anthracnose | success |
| S023 | Anthracnose | Anthracnose | 0.9987 | Downy Mildew | success | Anthracnose | success |
| S024 | Bacterial Wilt | Bacterial Wilt | 0.9996 | Downy Mildew | success | Bacterial Wilt | success |
| S025 | Bacterial Wilt | Gummy Stem Blight | 0.7946 | Downy Mildew | success | Gummy Stem Blight | success |
| S026 | Bacterial Wilt | Anthracnose | 0.6076 | Downy Mildew | success | Anthracnose | success |
| S027 | Bacterial Wilt | Bacterial Wilt | 0.9996 | Downy Mildew | success | Bacterial Wilt | success |
| S028 | Bacterial Wilt | Bacterial Wilt | 1.0000 | Bacterial Wilt | success | Bacterial Wilt | success |
| S029 | Bacterial Wilt | Bacterial Wilt | 0.9008 | None | parse_error | Bacterial Wilt | success |
| S030 | Bacterial Wilt | Bacterial Wilt | 0.9741 | Bacterial Wilt | success | Bacterial Wilt | success |
| S031 | Bacterial Wilt | Bacterial Wilt | 0.9997 | Bacterial Wilt | success | Bacterial Wilt | success |
| S032 | Bacterial Wilt | Bacterial Wilt | 0.9998 | Bacterial Wilt | success | Bacterial Wilt | success |
| S033 | Bacterial Wilt | Bacterial Wilt | 0.9966 | Bacterial Wilt | success | Bacterial Wilt | success |
| S034 | Bacterial Wilt | Bacterial Wilt | 0.9967 | Downy Mildew | success | Bacterial Wilt | success |
| S035 | Bacterial Wilt | Bacterial Wilt | 0.9997 | None | parse_error | Bacterial Wilt | success |
| S036 | Bacterial Wilt | Bacterial Wilt | 0.9915 | Gummy Stem Blight | success | Gummy Stem Blight | success |
| S037 | Bacterial Wilt | Bacterial Wilt | 0.8247 | Bacterial Wilt | success | Bacterial Wilt | success |
| S038 | Bacterial Wilt | Bacterial Wilt | 0.8882 | Downy Mildew | success | Bacterial Wilt | success |
| S039 | Bacterial Wilt | Bacterial Wilt | 0.9879 | Bacterial Wilt | success | Bacterial Wilt | success |
| S040 | Bacterial Wilt | Bacterial Wilt | 0.9999 | Bacterial Wilt | success | Bacterial Wilt | success |
| S041 | Bacterial Wilt | Bacterial Wilt | 0.9992 | Bacterial Wilt | success | Bacterial Wilt | success |
| S042 | Bacterial Wilt | Bacterial Wilt | 1.0000 | Bacterial Wilt | success | Bacterial Wilt | success |
| S043 | Bacterial Wilt | Bacterial Wilt | 1.0000 | None | parse_error | Bacterial Wilt | success |
| S044 | Bacterial Wilt | Bacterial Wilt | 0.9947 | Downy Mildew | success | Bacterial Wilt | success |
| S045 | Bacterial Wilt | Bacterial Wilt | 1.0000 | Downy Mildew | success | Bacterial Wilt | success |
| S046 | Bacterial Wilt | Bacterial Wilt | 1.0000 | Bacterial Wilt | success | Bacterial Wilt | success |
| S047 | Bacterial Wilt | Bacterial Wilt | 0.9711 | Downy Mildew | success | Bacterial Wilt | success |
| S048 | Belly Rot | Belly Rot | 0.9990 | Belly Rot | success | Belly Rot | success |
| S049 | Belly Rot | Belly Rot | 1.0000 | Belly Rot | success | Belly Rot | success |
| S050 | Belly Rot | Belly Rot | 1.0000 | Belly Rot | success | Belly Rot | success |
| S051 | Belly Rot | Belly Rot | 1.0000 | None | parse_error | Belly Rot | success |
| S052 | Belly Rot | Belly Rot | 1.0000 | Fresh Cucumber | success | Belly Rot | success |
| S053 | Belly Rot | Belly Rot | 1.0000 | Anthracnose | success | Belly Rot | success |
| S054 | Belly Rot | Belly Rot | 1.0000 | Belly Rot | success | Belly Rot | success |
| S055 | Belly Rot | Belly Rot | 1.0000 | Fresh Cucumber | success | Belly Rot | success |
| S056 | Belly Rot | Belly Rot | 1.0000 | Belly Rot | success | Belly Rot | success |
| S057 | Belly Rot | Belly Rot | 1.0000 | Anthracnose | success | Belly Rot | success |
| S058 | Belly Rot | Belly Rot | 1.0000 | Belly Rot | success | Belly Rot | success |
| S059 | Belly Rot | Belly Rot | 1.0000 | Anthracnose | success | Belly Rot | success |
| S060 | Belly Rot | Belly Rot | 1.0000 | Belly Rot | success | Belly Rot | success |
| S061 | Belly Rot | Belly Rot | 0.9999 | Belly Rot | success | Belly Rot | success |
| S062 | Belly Rot | Belly Rot | 1.0000 | None | parse_error | Belly Rot | success |
| S063 | Belly Rot | Belly Rot | 1.0000 | Belly Rot | success | Belly Rot | success |
| S064 | Belly Rot | Belly Rot | 0.9996 | Anthracnose | success | Belly Rot | success |
| S065 | Belly Rot | Belly Rot | 0.9970 | Belly Rot | success | Belly Rot | success |
| S066 | Belly Rot | Belly Rot | 0.9947 | Belly Rot | success | Belly Rot | success |
| S067 | Belly Rot | Belly Rot | 0.9963 | Belly Rot | success | Belly Rot | success |
| S068 | Belly Rot | Belly Rot | 1.0000 | Belly Rot | success | Belly Rot | success |
| S069 | Belly Rot | Belly Rot | 0.9845 | Belly Rot | success | Belly Rot | success |
| S070 | Belly Rot | Belly Rot | 1.0000 | Belly Rot | success | Belly Rot | success |
| S071 | Belly Rot | Belly Rot | 1.0000 | Belly Rot | success | Belly Rot | success |
| S072 | Downy Mildew | Fresh Leaf | 0.8610 | Downy Mildew | success | Downy Mildew | success |
| S073 | Downy Mildew | Fresh Leaf | 0.9975 | Downy Mildew | success | Fresh Leaf | success |
| S074 | Downy Mildew | Fresh Leaf | 0.9777 | Downy Mildew | success | Fresh Leaf | success |
| S075 | Downy Mildew | Downy Mildew | 0.9930 | Downy Mildew | success | Downy Mildew | success |
| S076 | Downy Mildew | Downy Mildew | 0.9968 | Downy Mildew | success | Downy Mildew | success |
| S077 | Downy Mildew | Downy Mildew | 0.9854 | Downy Mildew | success | Downy Mildew | success |
| S078 | Downy Mildew | Downy Mildew | 0.9992 | Downy Mildew | success | Downy Mildew | success |
| S079 | Downy Mildew | Downy Mildew | 0.9971 | Downy Mildew | success | Downy Mildew | success |
| S080 | Downy Mildew | Downy Mildew | 0.9997 | Downy Mildew | success | Downy Mildew | success |
| S081 | Downy Mildew | Downy Mildew | 0.9898 | Downy Mildew | success | Downy Mildew | success |
| S082 | Downy Mildew | Downy Mildew | 0.9887 | Downy Mildew | success | Downy Mildew | success |
| S083 | Downy Mildew | Downy Mildew | 0.9996 | Downy Mildew | success | Downy Mildew | success |
| S084 | Downy Mildew | Downy Mildew | 1.0000 | Downy Mildew | success | Downy Mildew | success |
| S085 | Downy Mildew | Downy Mildew | 1.0000 | Downy Mildew | success | Downy Mildew | success |
| S086 | Downy Mildew | Downy Mildew | 0.9795 | Downy Mildew | success | Downy Mildew | success |
| S087 | Downy Mildew | Downy Mildew | 0.9925 | Downy Mildew | success | Downy Mildew | success |
| S088 | Downy Mildew | Downy Mildew | 0.9592 | Downy Mildew | success | Downy Mildew | success |
| S089 | Downy Mildew | Downy Mildew | 0.5176 | Downy Mildew | success | Downy Mildew | success |
| S090 | Downy Mildew | Anthracnose | 0.9650 | Anthracnose | success | Anthracnose | success |
| S091 | Downy Mildew | Downy Mildew | 1.0000 | Downy Mildew | success | Downy Mildew | success |
| S092 | Downy Mildew | Downy Mildew | 1.0000 | Downy Mildew | success | Downy Mildew | success |
| S093 | Downy Mildew | Downy Mildew | 1.0000 | Downy Mildew | success | Downy Mildew | success |
| S094 | Downy Mildew | Downy Mildew | 0.9976 | Downy Mildew | success | Downy Mildew | success |
| S095 | Downy Mildew | Downy Mildew | 0.9993 | Downy Mildew | success | Downy Mildew | success |
| S096 | Fresh Cucumber | Fresh Cucumber | 1.0000 | Fresh Cucumber | success | Fresh Cucumber | success |
| S097 | Fresh Cucumber | Fresh Cucumber | 0.5447 | Fresh Cucumber | success | Fresh Cucumber | success |
| S098 | Fresh Cucumber | Fresh Cucumber | 0.9999 | Fresh Cucumber | success | Fresh Cucumber | success |
| S099 | Fresh Cucumber | Fresh Cucumber | 0.9375 | Fresh Cucumber | success | Fresh Cucumber | success |
| S100 | Fresh Cucumber | Fresh Cucumber | 0.9940 | Fresh Cucumber | success | Fresh Cucumber | success |
| S101 | Fresh Cucumber | Fresh Cucumber | 0.9997 | Fresh Cucumber | success | Fresh Cucumber | success |
| S102 | Fresh Cucumber | Belly Rot | 0.8396 | Fresh Cucumber | success | Fresh Cucumber | success |
| S103 | Fresh Cucumber | Fresh Cucumber | 1.0000 | Fresh Cucumber | success | Fresh Cucumber | success |
| S104 | Fresh Cucumber | Fresh Cucumber | 0.9996 | Fresh Cucumber | success | Fresh Cucumber | success |
| S105 | Fresh Cucumber | Fresh Cucumber | 1.0000 | Fresh Cucumber | success | Fresh Cucumber | success |
| S106 | Fresh Cucumber | Fresh Cucumber | 1.0000 | Fresh Cucumber | success | Fresh Cucumber | success |
| S107 | Fresh Cucumber | Fresh Cucumber | 0.9999 | Fresh Cucumber | success | Fresh Cucumber | success |
| S108 | Fresh Cucumber | Fresh Cucumber | 1.0000 | Fresh Cucumber | success | Fresh Cucumber | success |
| S109 | Fresh Cucumber | Fresh Cucumber | 1.0000 | Fresh Cucumber | success | Fresh Cucumber | success |
| S110 | Fresh Cucumber | Fresh Cucumber | 1.0000 | Fresh Cucumber | success | Fresh Cucumber | success |
| S111 | Fresh Cucumber | Fresh Cucumber | 1.0000 | Fresh Cucumber | success | Fresh Cucumber | success |
| S112 | Fresh Cucumber | Fresh Cucumber | 1.0000 | Fresh Cucumber | success | Fresh Cucumber | success |
| S113 | Fresh Cucumber | Fresh Cucumber | 1.0000 | Fresh Cucumber | success | Fresh Cucumber | success |
| S114 | Fresh Cucumber | Fresh Cucumber | 1.0000 | Fresh Cucumber | success | Fresh Cucumber | success |
| S115 | Fresh Cucumber | Fresh Cucumber | 1.0000 | Fresh Cucumber | success | Fresh Cucumber | success |
| S116 | Fresh Cucumber | Fresh Cucumber | 0.9992 | Fresh Cucumber | success | Fresh Cucumber | success |
| S117 | Fresh Cucumber | Fresh Cucumber | 1.0000 | Fresh Cucumber | success | Fresh Cucumber | success |
| S118 | Fresh Cucumber | Fresh Cucumber | 1.0000 | Fresh Cucumber | success | Fresh Cucumber | success |
| S119 | Fresh Cucumber | Fresh Cucumber | 1.0000 | Fresh Cucumber | success | Fresh Cucumber | success |
| S120 | Fresh Leaf | Fresh Leaf | 1.0000 | Fresh Leaf | success | Fresh Leaf | success |
| S121 | Fresh Leaf | Fresh Leaf | 0.9561 | Fresh Leaf | success | Fresh Leaf | success |
| S122 | Fresh Leaf | Fresh Leaf | 0.9919 | Fresh Leaf | success | Fresh Leaf | success |
| S123 | Fresh Leaf | Fresh Leaf | 0.5974 | Fresh Leaf | success | Fresh Leaf | success |
| S124 | Fresh Leaf | Fresh Leaf | 0.9941 | Fresh Leaf | success | Fresh Leaf | success |
| S125 | Fresh Leaf | Fresh Leaf | 1.0000 | Fresh Leaf | success | Fresh Leaf | success |
| S126 | Fresh Leaf | Fresh Leaf | 0.9996 | Fresh Leaf | success | Fresh Leaf | success |
| S127 | Fresh Leaf | Fresh Leaf | 1.0000 | Fresh Leaf | success | Fresh Leaf | success |
| S128 | Fresh Leaf | Fresh Leaf | 0.9999 | Fresh Leaf | success | Fresh Leaf | success |
| S129 | Fresh Leaf | Fresh Leaf | 1.0000 | Fresh Leaf | success | Fresh Leaf | success |
| S130 | Fresh Leaf | Fresh Leaf | 1.0000 | Fresh Leaf | success | Fresh Leaf | success |
| S131 | Fresh Leaf | Bacterial Wilt | 0.5387 | Fresh Leaf | success | Fresh Leaf | success |
| S132 | Fresh Leaf | Fresh Leaf | 0.9998 | Fresh Leaf | success | Fresh Leaf | success |
| S133 | Fresh Leaf | Fresh Leaf | 1.0000 | Fresh Leaf | success | Fresh Leaf | success |
| S134 | Fresh Leaf | Fresh Leaf | 0.9965 | Fresh Leaf | success | Fresh Leaf | success |
| S135 | Fresh Leaf | Fresh Leaf | 0.9998 | Fresh Leaf | success | Fresh Leaf | success |
| S136 | Fresh Leaf | Fresh Leaf | 0.9999 | Fresh Leaf | success | Fresh Leaf | success |
| S137 | Fresh Leaf | Fresh Leaf | 0.9985 | Fresh Leaf | success | Fresh Leaf | success |
| S138 | Fresh Leaf | Fresh Leaf | 0.9999 | Fresh Leaf | success | Fresh Leaf | success |
| S139 | Fresh Leaf | Fresh Leaf | 0.9998 | Fresh Leaf | success | Fresh Leaf | success |
| S140 | Fresh Leaf | Fresh Leaf | 0.5767 | Fresh Leaf | success | Fresh Leaf | success |
| S141 | Fresh Leaf | Fresh Leaf | 0.9994 | Fresh Leaf | success | Fresh Leaf | success |
| S142 | Fresh Leaf | Fresh Leaf | 1.0000 | Downy Mildew | success | Fresh Leaf | success |
| S143 | Fresh Leaf | Fresh Leaf | 1.0000 | Downy Mildew | success | Fresh Leaf | success |
| S144 | Gummy Stem Blight | Gummy Stem Blight | 0.9992 | Downy Mildew | success | None | parse_error |
| S145 | Gummy Stem Blight | Gummy Stem Blight | 0.9995 | Downy Mildew | success | Downy Mildew | success |
| S146 | Gummy Stem Blight | Gummy Stem Blight | 0.9363 | Downy Mildew | success | Gummy Stem Blight | success |
| S147 | Gummy Stem Blight | Gummy Stem Blight | 0.4330 | Downy Mildew | success | Gummy Stem Blight | success |
| S148 | Gummy Stem Blight | Gummy Stem Blight | 0.9983 | Downy Mildew | success | Gummy Stem Blight | success |
| S149 | Gummy Stem Blight | Gummy Stem Blight | 0.7047 | Downy Mildew | success | Gummy Stem Blight | success |
| S150 | Gummy Stem Blight | Gummy Stem Blight | 0.9559 | Downy Mildew | success | Gummy Stem Blight | success |
| S151 | Gummy Stem Blight | Gummy Stem Blight | 0.9913 | Downy Mildew | success | Gummy Stem Blight | success |
| S152 | Gummy Stem Blight | Fresh Leaf | 0.7987 | Downy Mildew | success | Downy Mildew | success |
| S153 | Gummy Stem Blight | Gummy Stem Blight | 0.9998 | Downy Mildew | success | Downy Mildew | success |
| S154 | Gummy Stem Blight | Gummy Stem Blight | 0.9974 | Downy Mildew | success | Gummy Stem Blight | success |
| S155 | Gummy Stem Blight | Gummy Stem Blight | 1.0000 | Gummy Stem Blight | success | Gummy Stem Blight | success |
| S156 | Gummy Stem Blight | Gummy Stem Blight | 0.9998 | Downy Mildew | success | Gummy Stem Blight | success |
| S157 | Gummy Stem Blight | Gummy Stem Blight | 0.7374 | Downy Mildew | success | Gummy Stem Blight | success |
| S158 | Gummy Stem Blight | Gummy Stem Blight | 0.9993 | Downy Mildew | success | Gummy Stem Blight | success |
| S159 | Gummy Stem Blight | Gummy Stem Blight | 1.0000 | Downy Mildew | success | None | parse_error |
| S160 | Gummy Stem Blight | Gummy Stem Blight | 1.0000 | Downy Mildew | success | Downy Mildew | success |
| S161 | Gummy Stem Blight | Gummy Stem Blight | 0.9894 | Downy Mildew | success | None | parse_error |
| S162 | Gummy Stem Blight | Gummy Stem Blight | 1.0000 | Downy Mildew | success | Gummy Stem Blight | success |
| S163 | Gummy Stem Blight | Gummy Stem Blight | 0.9998 | Downy Mildew | success | Gummy Stem Blight | success |
| S164 | Gummy Stem Blight | Gummy Stem Blight | 0.9175 | Downy Mildew | success | Gummy Stem Blight | success |
| S165 | Gummy Stem Blight | Gummy Stem Blight | 0.9909 | Downy Mildew | success | Gummy Stem Blight | success |
| S166 | Gummy Stem Blight | Gummy Stem Blight | 0.9998 | Downy Mildew | success | Gummy Stem Blight | success |
| S167 | Gummy Stem Blight | Gummy Stem Blight | 1.0000 | Downy Mildew | success | Gummy Stem Blight | success |
| S168 | Pythium Fruit Rot | Belly Rot | 0.8113 | Pythium Fruit Rot | success | Belly Rot | success |
| S169 | Pythium Fruit Rot | Pythium Fruit Rot | 0.9973 | Pythium Fruit Rot | success | Pythium Fruit Rot | success |
| S170 | Pythium Fruit Rot | Pythium Fruit Rot | 0.8944 | Belly Rot | success | Pythium Fruit Rot | success |
| S171 | Pythium Fruit Rot | Belly Rot | 0.9913 | Pythium Fruit Rot | success | Belly Rot | success |
| S172 | Pythium Fruit Rot | Pythium Fruit Rot | 1.0000 | Pythium Fruit Rot | success | Pythium Fruit Rot | success |
| S173 | Pythium Fruit Rot | Pythium Fruit Rot | 1.0000 | Pythium Fruit Rot | success | Pythium Fruit Rot | success |
| S174 | Pythium Fruit Rot | Pythium Fruit Rot | 1.0000 | Pythium Fruit Rot | success | Pythium Fruit Rot | success |
| S175 | Pythium Fruit Rot | Pythium Fruit Rot | 1.0000 | Pythium Fruit Rot | success | Pythium Fruit Rot | success |
| S176 | Pythium Fruit Rot | Pythium Fruit Rot | 1.0000 | Pythium Fruit Rot | success | Pythium Fruit Rot | success |
| S177 | Pythium Fruit Rot | Pythium Fruit Rot | 1.0000 | Pythium Fruit Rot | success | Pythium Fruit Rot | success |
| S178 | Pythium Fruit Rot | Pythium Fruit Rot | 1.0000 | Pythium Fruit Rot | success | Pythium Fruit Rot | success |
| S179 | Pythium Fruit Rot | Pythium Fruit Rot | 1.0000 | Pythium Fruit Rot | success | Pythium Fruit Rot | success |
| S180 | Pythium Fruit Rot | Pythium Fruit Rot | 1.0000 | Pythium Fruit Rot | success | Pythium Fruit Rot | success |
| S181 | Pythium Fruit Rot | Pythium Fruit Rot | 1.0000 | Pythium Fruit Rot | success | Pythium Fruit Rot | success |
| S182 | Pythium Fruit Rot | Pythium Fruit Rot | 1.0000 | Pythium Fruit Rot | success | Pythium Fruit Rot | success |
| S183 | Pythium Fruit Rot | Pythium Fruit Rot | 1.0000 | Pythium Fruit Rot | success | Pythium Fruit Rot | success |
| S184 | Pythium Fruit Rot | Pythium Fruit Rot | 1.0000 | Pythium Fruit Rot | success | Pythium Fruit Rot | success |
| S185 | Pythium Fruit Rot | Pythium Fruit Rot | 1.0000 | Pythium Fruit Rot | success | Pythium Fruit Rot | success |
| S186 | Pythium Fruit Rot | Pythium Fruit Rot | 1.0000 | Pythium Fruit Rot | success | Pythium Fruit Rot | success |
| S187 | Pythium Fruit Rot | Pythium Fruit Rot | 1.0000 | Pythium Fruit Rot | success | Pythium Fruit Rot | success |
| S188 | Pythium Fruit Rot | Pythium Fruit Rot | 1.0000 | Pythium Fruit Rot | success | Pythium Fruit Rot | success |
| S189 | Pythium Fruit Rot | Pythium Fruit Rot | 1.0000 | Pythium Fruit Rot | success | Pythium Fruit Rot | success |
| S190 | Pythium Fruit Rot | Pythium Fruit Rot | 1.0000 | Pythium Fruit Rot | success | Pythium Fruit Rot | success |
| S191 | Pythium Fruit Rot | Pythium Fruit Rot | 1.0000 | Pythium Fruit Rot | success | Pythium Fruit Rot | success |

## 8. 局限性说明

- 本轮实验使用全部 **191张** 测试集，结果具有参考价值，但仅限单一测试集、单一提示词配置。
- B/C组的提示词和配置在本轮实验中固定，未根据结果进行调整后重新评价。
- B组存在解析失败（模型返回内容无法解析为JSON），实际有效分类数少于191。
- C组引入A组概率作为参考后净纠错为负，说明A组错误概率可能误导视觉模型，需谨慎使用。
