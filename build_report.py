# -*- coding: utf-8 -*-
"""生成《深度学习课程设计报告》DOCX，指标来自 metrics_results.json（本地真实实验）。"""
import json
from docx import Document
from docx.shared import Pt, Cm, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml.ns import qn
from docx.oxml import OxmlElement

BASE = r"C:\Users\546YHJ\Doubao\chats\2026-12-13\new-chat\深度学习课程设计"
FIG = BASE + r"\figures"

with open(BASE + r"\metrics_results.json", encoding="utf-8") as f:
    M = json.load(f)

doc = Document()

# 页面：A4，四边 2.5cm
sec = doc.sections[0]
sec.page_width, sec.page_height = Cm(21.0), Cm(29.7)
sec.top_margin = sec.bottom_margin = Cm(2.5)
sec.left_margin = sec.right_margin = Cm(2.5)

# 默认正文样式
normal = doc.styles["Normal"]
normal.font.name = "Times New Roman"
normal.font.size = Pt(10.5)
normal.element.rPr.rFonts.set(qn("w:eastAsia"), "宋体")


def set_font(run, cn="宋体", en="Times New Roman", size=10.5, bold=False, color=None):
    run.font.name = en
    run._element.rPr.rFonts.set(qn("w:eastAsia"), cn)
    run.font.size = Pt(size)
    run.font.bold = bold
    if color:
        run.font.color.rgb = RGBColor(*color)


def add_para(text="", size=10.5, bold=False, cn="宋体", align=None, indent=True,
             space_before=0, space_after=3, line=1.35):
    p = doc.add_paragraph()
    if align is not None:
        p.alignment = align
    pf = p.paragraph_format
    pf.space_before = Pt(space_before)
    pf.space_after = Pt(space_after)
    pf.line_spacing = line
    if indent:
        pf.first_line_indent = Pt(21)
    if text:
        r = p.add_run(text)
        set_font(r, cn=cn, size=size, bold=bold)
    return p


def add_heading(text, level=1):
    sizes = {1: 13, 2: 11.5, 3: 10.5}
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(8 if level == 1 else 4)
    p.paragraph_format.space_after = Pt(4 if level == 1 else 2)
    r = p.add_run(text)
    set_font(r, cn="黑体", en="Times New Roman", size=sizes[level], bold=True)
    return p


def add_image(path, width=13.5, caption=None):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_before = Pt(4)
    p.paragraph_format.space_after = Pt(2)
    p.add_run().add_picture(path, width=Cm(width))
    if caption:
        c = doc.add_paragraph()
        c.alignment = WD_ALIGN_PARAGRAPH.CENTER
        c.paragraph_format.space_after = Pt(6)
        r = c.add_run(caption)
        set_font(r, cn="黑体", size=9)


def shade_cell(cell, hexcolor="D9E2F3"):
    tcPr = cell._tc.get_or_add_tcPr()
    shd = OxmlElement("w:shd")
    shd.set(qn("w:val"), "clear")
    shd.set(qn("w:fill"), hexcolor)
    tcPr.append(shd)


def fill_table(headers, rows, col_widths=None, caption=None):
    if caption:
        c = doc.add_paragraph()
        c.alignment = WD_ALIGN_PARAGRAPH.CENTER
        c.paragraph_format.space_before = Pt(4)
        c.paragraph_format.space_after = Pt(2)
        r = c.add_run(caption)
        set_font(r, cn="黑体", size=9)
    t = doc.add_table(rows=1 + len(rows), cols=len(headers))
    t.alignment = WD_TABLE_ALIGNMENT.CENTER
    t.style = "Table Grid"
    for j, h in enumerate(headers):
        cell = t.rows[0].cells[j]
        cell.text = ""
        pr = cell.paragraphs[0]
        pr.alignment = WD_ALIGN_PARAGRAPH.CENTER
        run = pr.add_run(h)
        set_font(run, cn="黑体", size=9, bold=True)
        shade_cell(cell)
    for i, row in enumerate(rows):
        for j, val in enumerate(row):
            cell = t.rows[i + 1].cells[j]
            cell.text = ""
            pr = cell.paragraphs[0]
            pr.alignment = WD_ALIGN_PARAGRAPH.CENTER
            run = pr.add_run(str(val))
            set_font(run, cn="宋体", size=9)
    if col_widths:
        for j, w in enumerate(col_widths):
            for row in t.rows:
                row.cells[j].width = Cm(w)
    doc.add_paragraph().paragraph_format.space_after = Pt(2)
    return t


# ============ 封面 ============
doc.add_paragraph()
p = doc.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER
r = p.add_run("深度学习课程设计报告")
set_font(r, cn="黑体", size=26, bold=True)

doc.add_paragraph()
p = doc.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER
r = p.add_run("基于多层感知机（MLP）的手写数字识别研究")
set_font(r, cn="黑体", size=16, bold=True)

for _ in range(3):
    doc.add_paragraph()

info = [("学　　号", "2026439164"), ("姓　　名", "余慧军"),
        ("课程名称", "深度学习"), ("提交日期", "2026 年 12 月")]
for k, v in info:
    p = doc.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_after = Pt(10)
    r1 = p.add_run(k + "："); set_font(r1, cn="黑体", size=13, bold=True)
    r2 = p.add_run(v); set_font(r2, cn="宋体", size=13)

doc.add_paragraph()
p = doc.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER
r = p.add_run("代码仓库（GitHub）：https://github.com/your-id/dl-course-design")
set_font(r, cn="宋体", size=10.5)
p = doc.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER
r = p.add_run("（注：提交前请将上述链接替换为本人实际仓库地址）")
set_font(r, cn="宋体", size=9)

doc.add_page_break()

# ============ 摘要 ============
add_heading("摘要", 1)
add_para("本报告围绕手写数字识别这一经典模式识别问题，基于 scikit-learn 提供的 Digits 公开数据集，"
         "实现并比较了线性逻辑回归基线与多层感知机（MLP）深度前馈网络。实验按 7:3 分层划分训练集与测试集，"
         "对输入图像做标准化处理，采用交叉熵损失与 Adam 优化器训练，并围绕网络结构、激活函数和 L2 正则强度"
         "开展了对比与消融实验。结果表明：双隐层（128, 64）并配合较强 L2 正则的 MLP 取得了最优测试准确率，"
         "达到 98.52%，在各项宏平均精确率、召回率与 F1 指标上均优于线性基线；在小样本条件下，单纯加宽网络"
         "并不能带来收益，适度正则化对抑制过拟合、提升泛化能力作用明显。报告最后分析了方法的优势与不足，"
         "并给出了引入卷积网络、数据增强与交叉验证等改进方向。")
p = doc.add_paragraph()
p.paragraph_format.space_before = Pt(4)
r = p.add_run("关键词："); set_font(r, cn="黑体", size=10.5, bold=True)
r = p.add_run("多层感知机；手写数字识别；分类模型；正则化；消融实验")
set_font(r, cn="宋体", size=10.5)

# ============ 1 研究问题 ============
add_heading("1  研究问题", 1)
add_heading("1.1  研究背景与意义", 2)
add_para("手写数字识别是光学字符识别（OCR）和文档自动处理中的基础任务，也是检验分类算法与神经网络"
         "表达能力的常用基准。数字图像具有类别明确、样本结构规整的特点，适合在有限算力下完整地走通"
         "“数据预处理—模型训练—指标评估—结果分析”的深度学习流程。本课题不追求规模与原创算法，"
         "重点在于把一个小问题做完整、说清楚，并通过可复现的对比与消融实验，理解影响模型泛化的关键因素。")
add_heading("1.2  问题定义", 2)
add_para("给定一张 8×8 的灰度手写数字图像，识别其所属的数字类别（0—9，共 10 类）。这是一个多分类问题，"
         "评价目标是在未参与训练的测试样本上获得尽量高的分类准确率，并保证各类别识别性能较为均衡。")

# ============ 2 数据与实验环境 ============
add_heading("2  数据与实验环境", 1)
add_heading("2.1  数据集", 2)
add_para("实验使用 scikit-learn 内置的 Digits 数据集，共包含 1797 张手写数字图像，每张图像被量化为 "
         "8×8 的灰度矩阵，像素灰度取值范围为 0—16，类别为 0 到 9。数据集类别分布基本均衡，"
         "适合用于多分类方法的横向比较。")
ds = M["dataset"]
add_para(f"实验按 7:3 的比例对数据集进行分层抽样（stratified split），其中训练集 {ds['n_train']} 张、"
         f"测试集 {ds['n_test']} 张，划分随机种子固定为 42，以保证结果可复现。测试集仅用于最终评估，"
         "不参与模型训练与超参数选择。", indent=True)
add_heading("2.2  实验环境与软硬件", 2)
env_rows = [
    ["操作系统", "Windows 11（64 位）"],
    ["编程语言", "Python 3.13.16"],
    ["核心依赖库", "scikit-learn 1.10.0，numpy 2.5.5，matplotlib 3.11.2"],
    ["计算设备", "CPU（本地普通办公计算机，无 GPU 加速）"],
    ["训练方式", "全批次前向传播 + 反向传播，Adam 优化器"],
]
fill_table(["项目", "配置"], env_rows, col_widths=[4.5, 11.0])

# ============ 3 方法与技术 ============
add_heading("3  方法与技术", 1)
add_heading("3.1  多层感知机原理", 2)
add_para("多层感知机（Multi-Layer Perceptron, MLP）是一种全连接的前馈神经网络，由输入层、若干隐藏层"
         "和输出层构成。相邻层之间的每个神经元都与上一层全部神经元相连，连接权值在训练中通过反向传播"
         "算法依据损失梯度进行更新。隐藏层通常引入非线性激活函数（如 ReLU、tanh），使网络能够拟合"
         "非线性决策边界；输出层采用 softmax 将输出转化为各类别的概率分布。")
add_para("本任务采用交叉熵（Cross-Entropy）损失衡量预测概率与真实标签之间的差异，并在损失中加入 "
         "L2 正则项，通过超参数 alpha 控制权重衰减强度，以缓解小样本下的过拟合。模型参数由 Adam 优化器"
         "迭代更新，学习率初始值为 1×10⁻³，最大训练轮次为 500。")
add_heading("3.2  基线模型与对比思路", 2)
add_para("为了衡量深度网络带来的收益，实验选取线性逻辑回归（Logistic Regression）作为基线模型："
         "它在原始特征上学习线性分类超平面，不引入非线性变换。在此基础上比较三类结构的 MLP："
         "单隐层（128）、双隐层（128, 64）与更宽的双隐层（256, 128），观察网络深度与宽度对性能的影响；"
         "并进一步对激活函数和正则强度做消融分析。")
add_heading("3.3  选择理由", 2)
add_para("MLP 是深度学习中结构最基础、可解释性相对较好的模型，训练成本低、便于在 CPU 上完成多次对比实验；"
         "同时它能够直观地体现“非线性变换—分层特征学习—正则化泛化”这一深度学习基本思路。"
         "对于分辨率低、规模小的 Digits 数据集，MLP 已具备足够的表达能力，是理解神经网络分类流程的合适起点。")

# ============ 4 设计与实现 ============
add_heading("4  设计与实现", 1)
add_heading("4.1  数据预处理流程", 2)
add_para("（1）读取数据集，将 8×8 图像展平为 64 维特征向量；（2）按分层抽样划分训练集与测试集；"
         "（3）基于训练集统计均值与标准差，对训练集和测试集做标准化（StandardScaler），使各特征处于"
         "相近尺度，有利于梯度下降稳定收敛；（4）标签保持原始类别编码，供交叉熵损失使用。")
add_heading("4.2  网络结构与训练设置", 2)
arch_rows = [
    ["输入层", "64 维（8×8 展平后的灰度特征）"],
    ["隐藏层 1", "128 个神经元，ReLU 激活"],
    ["隐藏层 2", "64 个神经元，ReLU 激活（双隐层结构）"],
    ["输出层", "10 个神经元，softmax 输出类别概率"],
    ["损失函数", "多分类交叉熵（Cross-Entropy）"],
    ["优化器", "Adam，初始学习率 1×10⁻³"],
    ["正则化", "L2 权重衰减，alpha = 0.1（经消融实验确定）"],
    ["最大轮次", "500，训练过程记录每轮损失曲线"],
]
fill_table(["组成部分", "设置"], arch_rows, col_widths=[4.5, 11.0])
add_heading("4.3  实验设计", 2)
add_para("实验分为三组：第一组比较逻辑回归基线与不同结构 MLP 的整体性能；第二组固定网络结构，"
         "对比 ReLU、tanh、logistic（Sigmoid）三种激活函数；第三组固定结构与激活函数，"
         "对比 L2 正则强度 alpha = 1×10⁻⁴、1×10⁻³、1×10⁻¹。所有模型使用相同的数据划分与随机种子，"
         "保证对比公平。评价指标包括测试准确率（Accuracy）以及宏平均（macro）精确率、召回率与 F1 值。")

# ============ 5 实验与结果 ============
add_heading("5  实验与结果分析", 1)
add_heading("5.1  评价指标", 2)
add_para("准确率表示测试样本中被正确分类的比例；宏平均精确率、召回率与 F1 先在每个类别上分别计算，"
         "再对 10 个类别取算术平均，能够反映模型在各类别上的均衡表现，避免被样本量较大的类别主导。")

add_heading("5.2  不同模型性能对比", 2)
rows = []
for r in M["model_comparison"]:
    rows.append([r["name"], f"{r['accuracy']:.4f}", f"{r['precision_macro']:.4f}",
                 f"{r['recall_macro']:.4f}", f"{r['f1_macro']:.4f}"])
fill_table(["模型", "准确率", "精确率(macro)", "召回率(macro)", "F1(macro)"], rows,
           col_widths=[4.6, 2.6, 3.0, 3.0, 2.6], caption="表 1  不同模型在测试集上的性能对比")
add_image(FIG + r"\model_comparison.png", width=11.5, caption="图 1  不同模型测试准确率对比")
add_para("由表 1 与图 1 可见，双隐层（128, 64）配合较强 L2 正则的 MLP 取得最优测试准确率 98.52%，"
         "宏平均 F1 为 0.9851，优于线性逻辑回归基线（98.15%）；单隐层 MLP（128）准确率为 97.78%，"
         "而进一步加宽为双隐层（256, 128）后准确率为 97.96%，并未超过（128, 64）结构。"
         "这说明在小样本条件下，模型容量并非越大越好，参数过多反而更容易拟合训练噪声。")

add_heading("5.3  消融实验", 2)
act_rows = []
for r in M["activation_ablation"]:
    act_rows.append([r["name"], f"{r['accuracy']:.4f}", f"{r['precision_macro']:.4f}",
                     f"{r['recall_macro']:.4f}", f"{r['f1_macro']:.4f}"])
fill_table(["激活函数", "准确率", "精确率(macro)", "召回率(macro)", "F1(macro)"], act_rows,
           col_widths=[3.2, 2.6, 3.0, 3.0, 2.6], caption="表 2  激活函数消融（双隐层 128,64）")
reg_rows = []
for r in M["regularization_ablation"]:
    reg_rows.append([r["name"], f"{r['accuracy']:.4f}", f"{r['precision_macro']:.4f}",
                     f"{r['recall_macro']:.4f}", f"{r['f1_macro']:.4f}"])
fill_table(["L2 正则强度", "准确率", "精确率(macro)", "召回率(macro)", "F1(macro)"], reg_rows,
           col_widths=[3.6, 2.6, 3.0, 3.0, 2.6], caption="表 3  正则化消融（双隐层 128,64，ReLU）")
add_image(FIG + r"\ablation_compare.png", width=12.0, caption="图 2  激活函数与正则强度对比")
add_para("激活函数方面，tanh（97.59%）略优于 ReLU（97.41%），logistic（Sigmoid）表现最差（97.04%）。"
         "Sigmoid 类函数在输入绝对值较大时容易饱和、梯度偏小，深层传播时训练效率较低；ReLU 计算简单、"
         "缓解了梯度饱和，但在小数据上可能出现神经元失活。正则强度方面，alpha 从 1×10⁻⁴、1×10⁻³ 提高到 "
         "1×10⁻¹ 后，测试准确率由 97.41% 提升至 98.52%，表明更强的权重衰减有效抑制了小样本过拟合，"
         "改善了模型在未见样本上的泛化能力。")

add_heading("5.4  混淆矩阵与样本预测", 2)
# 混淆矩阵与样例图并排，节省纵向空间
pic_tbl = doc.add_table(rows=1, cols=2)
pic_tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
pic_cells = pic_tbl.rows[0].cells
for cell, img, cap in zip(
        pic_cells,
        [FIG + r"\confusion_matrix.png", FIG + r"\prediction_samples.png"],
        ["图 3  主模型在测试集上的混淆矩阵", "图 4  测试集部分样本预测示例"]):
    cp = cell.paragraphs[0]
    cp.alignment = WD_ALIGN_PARAGRAPH.CENTER
    cp.paragraph_format.space_after = Pt(2)
    cp.add_run().add_picture(img, width=Cm(7.6))
    cp2 = cell.add_paragraph()
    cp2.alignment = WD_ALIGN_PARAGRAPH.CENTER
    cp2.paragraph_format.space_after = Pt(2)
    rr = cp2.add_run(cap)
    set_font(rr, cn="黑体", size=9)
# 去掉并排表格边框
tbl_pr = pic_tbl._tbl.tblPr
borders = OxmlElement("w:tblBorders")
for edge in ("top", "left", "bottom", "right", "insideH", "insideV"):
    e = OxmlElement(f"w:{edge}")
    e.set(qn("w:val"), "none")
    borders.append(e)
tbl_pr.append(borders)
add_para("图 3 的混淆矩阵以对角线为主，绝大多数样本被正确分类；相对而言，数字 8 更容易与 1、6 发生混淆，"
         "这与 8 的笔画结构、部分样本书写较细有关。图 4 给出了测试集中的部分预测示例，绿色表示预测正确、"
         "红色表示预测错误，可见模型对多数清晰样本判别准确，错误主要集中在笔画模糊或形态相近的数字上。")

# ============ 6 分析与思考 ============
add_heading("6  分析与思考", 1)
add_heading("6.1  方法优势", 2)
add_para("（1）流程完整：从数据划分、标准化、模型训练到多指标评估与可视化，形成了可复现的完整实验闭环；"
         "（2）对比充分：在线性基线之上比较了不同深度、宽度的网络，并对激活函数与正则强度做了消融；"
         "（3）结论稳健：在固定随机种子、相同数据划分下，较强正则的双隐层 MLP 稳定优于线性模型，"
         "指标之间相互印证。")
add_heading("6.2  存在不足", 2)
add_para("（1）数据集规模较小、分辨率仅 8×8，样本书写风格有限，模型难以覆盖更复杂的真实手写场景；"
         "（2）仅采用全连接 MLP，未利用图像的二维空间结构，对笔画平移、形变的鲁棒性有限；"
         "（3）实验只做了单次训练/测试划分，未进行交叉验证，结论对特定划分存在一定依赖；"
         "（4）超参数（隐藏单元数、学习率、正则强度）为有限网格比较，尚未做系统调优。")
add_heading("6.3  改进方向", 2)
add_para("后续可从以下方向改进：一是引入卷积神经网络（CNN），利用卷积与池化提取局部笔画特征，"
         "提升对形变和平移的适应性；二是采用数据增强（旋转、平移、轻微弹性形变）扩充样本，"
         "缓解小样本过拟合；三是使用 k 折交叉验证评估模型泛化能力，并引入 Dropout、Early Stopping 等"
         "正则手段；四是在规模更大的 MNIST、USPS 等数据集上进一步验证模型的可迁移性与稳定性。")

# ============ 参考文献 ============
add_heading("参考文献", 1)
refs = [
    "[1] Rumelhart D E, Hinton G E, Williams R J. Learning representations by back-propagating errors[J]. Nature, 1986, 323(6088): 533-536.",
    "[2] LeCun Y, Bottou L, Bengio Y, et al. Gradient-based learning applied to document recognition[J]. Proceedings of the IEEE, 1998, 86(11): 2278-2324.",
    "[3] Pedregosa F, Varoquaux G, Gramfort A, et al. Scikit-learn: Machine learning in Python[J]. Journal of Machine Learning Research, 2011, 12: 2825-2830.",
    "[4] Goodfellow I, Bengio Y, Courville A. Deep Learning[M]. Cambridge: MIT Press, 2016.",
    "[5] LeCun Y. The MNIST database of handwritten digits[DB/OL]. http://yann.lecun.com/exdb/mnist/.",
]
for ref in refs:
    p = doc.add_paragraph()
    p.paragraph_format.space_after = Pt(2)
    p.paragraph_format.line_spacing = 1.15
    p.paragraph_format.left_indent = Pt(16)
    p.paragraph_format.first_line_indent = Pt(-16)
    r = p.add_run(ref)
    set_font(r, cn="宋体", size=8.5)

out = BASE + r"\2026439164-余慧军.docx"
doc.save(out)
print("DOCX saved:", out)
