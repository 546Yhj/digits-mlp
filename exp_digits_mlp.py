# -*- coding: utf-8 -*-
"""
深度学习课程设计实验：基于多层感知机(MLP)的手写数字识别
数据集：scikit-learn 自带 digits（1797 张 8x8 灰度图像，10 类）
对比：逻辑回归基线 / 不同结构 MLP / 激活函数消融 / 正则化消融
所有指标均由本脚本在本地真实训练后计算，结果保存到 metrics_results.json
"""
import json
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

from sklearn.datasets import load_digits
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler
from sklearn.linear_model import LogisticRegression
from sklearn.neural_network import MLPClassifier
from sklearn.metrics import (accuracy_score, precision_score, recall_score,
                             f1_score, confusion_matrix, classification_report)

plt.rcParams["font.sans-serif"] = ["SimHei", "Microsoft YaHei"]
plt.rcParams["axes.unicode_minus"] = False

RANDOM_STATE = 42
FIG_DIR = r"C:\Users\546YHJ\Doubao\chats\2026-12-13\new-chat\深度学习课程设计\figures"

# ---------- 1. 数据与实验环境 ----------
digits = load_digits()
X, y = digits.data, digits.target
X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.3, stratify=y, random_state=RANDOM_STATE)

scaler = StandardScaler()
X_train_s = scaler.fit_transform(X_train)
X_test_s = scaler.transform(X_test)

print(f"训练集: {X_train.shape[0]} 张, 测试集: {X_test.shape[0]} 张, 类别: {len(digits.target_names)}")


def evaluate(model, name):
    """训练并返回指标字典 + 预测结果。"""
    model.fit(X_train_s, y_train)
    pred = model.predict(X_test_s)
    metrics = {
        "name": name,
        "accuracy": round(accuracy_score(y_test, pred), 4),
        "precision_macro": round(precision_score(y_test, pred, average="macro"), 4),
        "recall_macro": round(recall_score(y_test, pred, average="macro"), 4),
        "f1_macro": round(f1_score(y_test, pred, average="macro"), 4),
    }
    return metrics, pred


# ---------- 2. 模型对比 ----------
results = []

# 基线：逻辑回归（线性模型）
lr = LogisticRegression(max_iter=2000, random_state=RANDOM_STATE)
m_lr, _ = evaluate(lr, "逻辑回归(基线)")
results.append(m_lr)

# 单隐层 MLP
mlp1 = MLPClassifier(hidden_layer_sizes=(128,), activation="relu",
                     alpha=1e-4, max_iter=500, solver="adam",
                     random_state=RANDOM_STATE, early_stopping=False)
m_mlp1, _ = evaluate(mlp1, "MLP 单隐层(128)")
results.append(m_mlp1)

# 主模型：双隐层 MLP（经正则化消融后采用较强 L2 正则）
mlp2 = MLPClassifier(hidden_layer_sizes=(128, 64), activation="relu",
                     alpha=1e-1, max_iter=500, solver="adam",
                     random_state=RANDOM_STATE, early_stopping=False)
m_mlp2, pred_main = evaluate(mlp2, "MLP 双隐层(128,64)")
results.append(m_mlp2)

# 更宽双隐层
mlp3 = MLPClassifier(hidden_layer_sizes=(256, 128), activation="relu",
                     alpha=1e-4, max_iter=500, solver="adam",
                     random_state=RANDOM_STATE, early_stopping=False)
m_mlp3, _ = evaluate(mlp3, "MLP 双隐层(256,128)")
results.append(m_mlp3)

# ---------- 3. 消融：激活函数 ----------
act_results = []
for act in ["relu", "tanh", "logistic"]:
    mdl = MLPClassifier(hidden_layer_sizes=(128, 64), activation=act,
                        alpha=1e-4, max_iter=500, solver="adam",
                        random_state=RANDOM_STATE)
    m, _ = evaluate(mdl, act)
    act_results.append(m)

# ---------- 4. 消融：L2 正则强度 ----------
reg_results = []
for alpha in [1e-4, 1e-3, 1e-1]:
    mdl = MLPClassifier(hidden_layer_sizes=(128, 64), activation="relu",
                         alpha=alpha, max_iter=500, solver="adam",
                         random_state=RANDOM_STATE)
    m, _ = evaluate(mdl, f"alpha={alpha}")
    reg_results.append(m)

# ---------- 5. 可视化 ----------
# 5.1 主模型训练损失曲线
plt.figure(figsize=(7, 4.5))
plt.plot(mlp2.loss_curve_, color="#1f77b4", linewidth=2)
plt.xlabel("迭代轮次 (Epoch)")
plt.ylabel("交叉熵损失 (Loss)")
plt.title("主模型 MLP 双隐层训练损失曲线")
plt.grid(alpha=0.3)
plt.tight_layout()
plt.savefig(f"{FIG_DIR}/loss_curve.png", dpi=150)
plt.close()

# 5.2 混淆矩阵
cm = confusion_matrix(y_test, pred_main)
plt.figure(figsize=(7, 6))
im = plt.imshow(cm, cmap="Blues")
plt.colorbar(im)
plt.xticks(range(10)); plt.yticks(range(10))
plt.xlabel("预测标签"); plt.ylabel("真实标签")
plt.title("主模型在测试集上的混淆矩阵")
for i in range(10):
    for j in range(10):
        plt.text(j, i, cm[i, j], ha="center", va="center",
                 color="white" if cm[i, j] > cm.max() / 2 else "black", fontsize=8)
plt.tight_layout()
plt.savefig(f"{FIG_DIR}/confusion_matrix.png", dpi=150)
plt.close()

# 5.3 模型对比柱状图
names = [r["name"] for r in results]
accs = [r["accuracy"] for r in results]
plt.figure(figsize=(8, 4.5))
bars = plt.bar(names, accs, color=["#9ecae1", "#6baed6", "#2171b5", "#08519c"])
for b, a in zip(bars, accs):
    plt.text(b.get_x() + b.get_width() / 2, a + 0.005, f"{a:.4f}",
             ha="center", fontsize=9)
plt.ylim(0.8, 1.0)
plt.ylabel("测试准确率")
plt.title("不同模型测试准确率对比")
plt.xticks(rotation=15)
plt.tight_layout()
plt.savefig(f"{FIG_DIR}/model_comparison.png", dpi=150)
plt.close()

# 5.4 激活函数 / 正则化对比
fig, axes = plt.subplots(1, 2, figsize=(11, 4.3))
axes[0].bar([r["name"] for r in act_results], [r["accuracy"] for r in act_results],
            color="#74c476")
axes[0].set_title("激活函数对比"); axes[0].set_ylabel("测试准确率")
for i, r in enumerate(act_results):
    axes[0].text(i, r["accuracy"] + 0.003, f"{r['accuracy']:.4f}", ha="center", fontsize=8)
axes[0].set_ylim(0.85, 1.0)

axes[1].bar([r["name"] for r in reg_results], [r["accuracy"] for r in reg_results],
            color="#fd8d3c")
axes[1].set_title("L2 正则强度对比"); axes[1].set_ylabel("测试准确率")
for i, r in enumerate(reg_results):
    axes[1].text(i, r["accuracy"] + 0.003, f"{r['accuracy']:.4f}", ha="center", fontsize=8)
axes[1].set_ylim(0.85, 1.0)
plt.tight_layout()
plt.savefig(f"{FIG_DIR}/ablation_compare.png", dpi=150)
plt.close()

# 5.5 测试样本预测示例（12 张）
idx = np.random.RandomState(RANDOM_STATE).choice(len(y_test), 12, replace=False)
fig, axes = plt.subplots(3, 4, figsize=(9, 6))
for ax, k in zip(axes.ravel(), idx):
    img = X_test[k].reshape(8, 8)
    true, pred = y_test[k], pred_main[k]
    ax.imshow(img, cmap="gray")
    color = "green" if true == pred else "red"
    ax.set_title(f"真值:{true} 预测:{pred}", color=color, fontsize=9)
    ax.axis("off")
plt.suptitle("测试集部分样本预测示例（绿=正确，红=错误）")
plt.tight_layout()
plt.savefig(f"{FIG_DIR}/prediction_samples.png", dpi=150)
plt.close()

# ---------- 6. 保存指标 ----------
output = {
    "dataset": {"n_train": int(X_train.shape[0]), "n_test": int(X_test.shape[0]),
                "n_classes": int(len(digits.target_names)), "image_size": "8x8"},
    "model_comparison": results,
    "activation_ablation": act_results,
    "regularization_ablation": reg_results,
}
with open(r"C:\Users\546YHJ\Doubao\chats\2026-12-13\new-chat\深度学习课程设计\metrics_results.json", "w", encoding="utf-8") as f:
    json.dump(output, f, ensure_ascii=False, indent=2)

print("\n=== 模型对比 ===")
for r in results:
    print(r)
print("\n=== 激活函数消融 ===")
for r in act_results:
    print(r)
print("\n=== 正则化消融 ===")
for r in reg_results:
    print(r)

print("\n=== 主模型分类报告 ===")
print(classification_report(y_test, pred_main, digits=4))
print("图表已保存至:", FIG_DIR)
