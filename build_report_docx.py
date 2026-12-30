import csv
import os
from docx import Document
from docx.enum.table import WD_TABLE_ALIGNMENT, WD_ALIGN_VERTICAL
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement, parse_xml
from docx.oxml.ns import nsdecls, qn
from docx.shared import Cm, Pt, RGBColor

FONT_ZH = "Microsoft JhengHei"
FONT_EN = "Times New Roman"

def set_run_font(run, size_pt=12, bold=False, italic=False, color=None, font_en=FONT_EN, font_zh=FONT_ZH):
    run.font.name = font_en
    run.font.size = Pt(size_pt)
    run.bold = bold
    run.italic = italic
    if color is not None:
        run.font.color.rgb = color
    rPr = run._r.get_or_add_rPr()
    rFonts = rPr.find(qn("w:rFonts"))
    if rFonts is None:
        rFonts = OxmlElement("w:rFonts")
        rPr.insert(0, rFonts)
    rFonts.set(qn("w:ascii"), font_en)
    rFonts.set(qn("w:hAnsi"), font_en)
    rFonts.set(qn("w:eastAsia"), font_zh)
    rFonts.set(qn("w:cs"), font_en)

def add_body_p(doc, text="", space_after=4, space_before=0, bold=False, align=WD_ALIGN_PARAGRAPH.JUSTIFY, size_pt=12):
    p = doc.add_paragraph()
    p.alignment = align
    pf = p.paragraph_format
    pf.line_spacing = 1.0
    pf.space_before = Pt(space_before)
    pf.space_after = Pt(space_after)
    if text:
        r = p.add_run(text)
        set_run_font(r, size_pt=size_pt, bold=bold)
    return p

def add_mixed_p(doc, parts, space_after=4, space_before=0, align=WD_ALIGN_PARAGRAPH.JUSTIFY):
    p = doc.add_paragraph()
    p.alignment = align
    pf = p.paragraph_format
    pf.line_spacing = 1.0
    pf.space_before = Pt(space_before)
    pf.space_after = Pt(space_after)
    for item in parts:
        txt = item[0]
        b = item[1] if len(item) > 1 else False
        it = item[2] if len(item) > 2 else False
        r = p.add_run(txt)
        set_run_font(r, size_pt=12, bold=b, italic=it)
    return p

def add_bullet(doc, lead_bold, rest_text):
    p = doc.add_paragraph(style="List Bullet")
    p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    pf = p.paragraph_format
    pf.line_spacing = 1.0
    pf.space_before = Pt(1)
    pf.space_after = Pt(2)
    if lead_bold:
        r1 = p.add_run(lead_bold)
        set_run_font(r1, size_pt=12, bold=True)
    r2 = p.add_run(rest_text)
    set_run_font(r2, size_pt=12)
    return p

def add_h1(doc, text):
    p = doc.add_paragraph()
    pf = p.paragraph_format
    pf.line_spacing = 1.0
    pf.space_before = Pt(14)
    pf.space_after = Pt(6)
    pf.keep_with_next = True
    r = p.add_run(text)
    set_run_font(r, size_pt=14, bold=True, color=RGBColor(0x1B, 0x36, 0x5D))
    pBdr = parse_xml(f'<w:pBdr {nsdecls("w")}><w:bottom w:val="single" w:sz="8" w:space="2" w:color="1B365D"/></w:pBdr>')
    p._p.get_or_add_pPr().append(pBdr)
    return p

def add_h2(doc, text):
    p = doc.add_paragraph()
    pf = p.paragraph_format
    pf.line_spacing = 1.0
    pf.space_before = Pt(9)
    pf.space_after = Pt(3)
    pf.keep_with_next = True
    r = p.add_run(text)
    set_run_font(r, size_pt=12.5, bold=True, color=RGBColor(0x2C, 0x52, 0x82))
    return p

def add_equation(doc, eq_text, eq_num=None):
    tbl = doc.add_table(rows=1, cols=2 if eq_num else 1)
    tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    tbl.autofit = False
    tblPr = tbl._tbl.tblPr
    borders = parse_xml(
        f'<w:tblBorders {nsdecls("w")}>'
        '<w:top w:val="none"/><w:left w:val="single" w:sz="12" w:color="4A6FA5"/>'
        '<w:bottom w:val="none"/><w:right w:val="none"/>'
        '<w:insideH w:val="none"/><w:insideV w:val="none"/>'
        '</w:tblBorders>'
    )
    tblPr.append(borders)
    c0 = tbl.cell(0, 0)
    c0.width = Cm(14.5 if eq_num else 16.0)
    c0._tc.get_or_add_tcPr().append(parse_xml(f'<w:shd {nsdecls("w")} w:fill="F4F7FA"/>'))
    p0 = c0.paragraphs[0]
    p0.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p0.paragraph_format.line_spacing = 1.0
    p0.paragraph_format.space_before = Pt(4)
    p0.paragraph_format.space_after = Pt(4)
    r0 = p0.add_run(eq_text)
    set_run_font(r0, size_pt=11.5, italic=False, font_en="Cambria Math", font_zh=FONT_ZH)
    if eq_num:
        c1 = tbl.cell(0, 1)
        c1.width = Cm(1.5)
        c1.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
        c1._tc.get_or_add_tcPr().append(parse_xml(f'<w:shd {nsdecls("w")} w:fill="F4F7FA"/>'))
        p1 = c1.paragraphs[0]
        p1.alignment = WD_ALIGN_PARAGRAPH.RIGHT
        p1.paragraph_format.space_before = Pt(4)
        p1.paragraph_format.space_after = Pt(4)
        r1 = p1.add_run(eq_num)
        set_run_font(r1, size_pt=10.5)
    sp = doc.add_paragraph()
    sp.paragraph_format.space_before = Pt(0)
    sp.paragraph_format.space_after = Pt(4)

def add_styled_table(doc, headers, rows, col_widths_cm=None, font_size=9.5, caption=None):
    if caption:
        pc = doc.add_paragraph()
        pc.alignment = WD_ALIGN_PARAGRAPH.CENTER
        pc.paragraph_format.space_before = Pt(6)
        pc.paragraph_format.space_after = Pt(3)
        pc.paragraph_format.keep_with_next = True
        rc = pc.add_run(caption)
        set_run_font(rc, size_pt=10.5, bold=True, color=RGBColor(0x1B, 0x36, 0x5D))

    tbl = doc.add_table(rows=1 + len(rows), cols=len(headers))
    tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    tbl.style = "Table Grid"
    tbl.autofit = False

    hdr_row = tbl.rows[0]
    trPr = hdr_row._tr.get_or_add_trPr()
    trPr.append(parse_xml(f'<w:tblHeader {nsdecls("w")}/>'))
    for j, h in enumerate(headers):
        cell = hdr_row.cells[j]
        cell.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
        cell._tc.get_or_add_tcPr().append(parse_xml(f'<w:shd {nsdecls("w")} w:fill="1B365D"/>'))
        if col_widths_cm:
            cell.width = Cm(col_widths_cm[j])
        p = cell.paragraphs[0]
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p.paragraph_format.line_spacing = 1.0
        p.paragraph_format.space_before = Pt(3)
        p.paragraph_format.space_after = Pt(3)
        r = p.add_run(str(h))
        set_run_font(r, size_pt=font_size, bold=True, color=RGBColor(0xFF, 0xFF, 0xFF))

    for i, row in enumerate(rows):
        tr = tbl.rows[i + 1]
        bg = "F2F6FA" if i % 2 == 1 else "FFFFFF"
        for j, val in enumerate(row):
            cell = tr.cells[j]
            cell.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
            cell._tc.get_or_add_tcPr().append(parse_xml(f'<w:shd {nsdecls("w")} w:fill="{bg}"/>'))
            if col_widths_cm:
                cell.width = Cm(col_widths_cm[j])
            p = cell.paragraphs[0]
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER
            p.paragraph_format.line_spacing = 1.0
            p.paragraph_format.space_before = Pt(2)
            p.paragraph_format.space_after = Pt(2)
            r = p.add_run(str(val))
            set_run_font(r, size_pt=font_size)

    sp = doc.add_paragraph()
    sp.paragraph_format.space_before = Pt(0)
    sp.paragraph_format.space_after = Pt(4)
    return tbl

def add_figure(doc, img_path, caption, width_cm=15.4):
    if not os.path.exists(img_path):
        add_body_p(doc, f"[找不到圖檔：{img_path}]")
        return
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_before = Pt(6)
    p.paragraph_format.space_after = Pt(2)
    p.paragraph_format.keep_with_next = True
    p.add_run().add_picture(img_path, width=Cm(width_cm))

    pc = doc.add_paragraph()
    pc.alignment = WD_ALIGN_PARAGRAPH.CENTER
    pc.paragraph_format.space_before = Pt(0)
    pc.paragraph_format.space_after = Pt(6)
    rc = pc.add_run(caption)
    set_run_font(rc, size_pt=10, italic=False, color=RGBColor(0x44, 0x44, 0x44))

def main():
    doc = Document()

    section = doc.sections[0]
    section.page_width = Cm(21.0)
    section.page_height = Cm(29.7)
    section.top_margin = Cm(2.0)
    section.bottom_margin = Cm(2.0)
    section.left_margin = Cm(2.2)
    section.right_margin = Cm(2.2)

    normal = doc.styles["Normal"]
    normal.font.name = FONT_EN
    normal.font.size = Pt(12)
    normal.paragraph_format.line_spacing = 1.0

    p_tag = add_body_p(doc, "高等密碼學（Advanced Cryptography）期末專題技術報告", space_after=6, bold=True,
                       align=WD_ALIGN_PARAGRAPH.CENTER, size_pt=11)
    p_tag.runs[0].font.color.rgb = RGBColor(0x4A, 0x6F, 0xA5)

    p_title = doc.add_paragraph()
    p_title.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_title.paragraph_format.line_spacing = 1.15
    p_title.paragraph_format.space_before = Pt(4)
    p_title.paragraph_format.space_after = Pt(4)
    rt = p_title.add_run("基於風險感知區域差分隱私（Rap-LI）之\n平滑式分數反轉機制設計、理論驗證與實驗評估")
    set_run_font(rt, size_pt=18, bold=True, color=RGBColor(0x1B, 0x36, 0x5D))

    p_en = doc.add_paragraph()
    p_en.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_en.paragraph_format.line_spacing = 1.0
    p_en.paragraph_format.space_after = Pt(8)
    re_ = p_en.add_run("Design, Formal Verification, and Empirical Evaluation of Soft Score-Reverse\nfor Risk-Aware Local Differential Privacy in LLM Inference (Rap-LI)")
    set_run_font(re_, size_pt=11, italic=True, color=RGBColor(0x55, 0x55, 0x55))

    add_styled_table(
        doc,
        ["項目", "內容"],
        [
            ["參考期刊論文", "Zhihuang Liu et al., \"Risk-Aware Privacy Preservation for LLM Inference,\" IEEE TIFS, Feb. 2026"],
            ["原始開源專案", "https://github.com/Cristliu/RapLI"],
            ["本專題核心改進", "平滑式分數反轉（Soft Score-Reverse）凸組合評分函數 u*_α 與 LDP 理論／實證驗證"],
            ["實驗環境", "Windows / Python 3.10 / PyTorch 2.11+cu128 / RTX 5060 Ti (16GB) / Ollama (llama3.1:8b)"],
        ],
        col_widths_cm=[3.8, 12.2],
        font_size=9.5,
    )

    add_h1(doc, "摘要")
    add_body_p(doc,
        "隨著雲端大型語言模型（Large Language Models, LLMs）推論服務的普及，使用者在提示詞（Prompt）中輸入個人識別資訊（Personally Identifiable Information, PII）與敏感語境已成為日常常態，卻也帶來嚴重的隱私洩漏風險。既有基於區域差分隱私（Local Differential Privacy, LDP）的文字淨化方法多採用均勻隱私預算 ε，忽略不同詞彙間的敏感度差異；IEEE TIFS 2026 發表之 Rap-LI 框架雖透過風險識別、異質預算分配與「高風險詞分數反轉（Score Reversal）」顯著改善隱私—效用權衡，但其反轉策略採非黑即白之二元設計：高風險詞（T_hs）完全反轉、中風險詞（T_ms）完全不反轉。實證上，中風險詞未受反轉保護時，在詞向量反演攻擊（EmbInv）下仍存在相當暴露風險（論文預設為 20.29%，ε=8.0 下更可達 32.42%）；反之，若如論文附錄 Ablation3 對中風險詞進行完全反轉，雖可降低攻擊成功率，卻容易造成過度語意扭曲。"
    )
    add_body_p(doc,
        "針對此結構性限制，本專題提出並實作單一且歸因乾淨的核心增強機制——平滑式分數反轉（Soft Score-Reverse）：以原始正規化分數與反轉分數之凸組合 u*_α 取代二元反轉開關（參數 α ∈ [0, 1]）。在理論層面，本專題證明 u*_α 仍滿足敏感度上界 Δ(u*_α) ≤ 1，因此嚴格保留原論文之 Token-level ε_(t,t')-LDP（Theorem V.1）與 Sentence-level d·ε_S-LDP（Theorem V.2）形式化保證，並以 30 組參數組合之數值模擬驗證無任何超界情形。在實驗層面，本專題於 NVIDIA RTX 5060 Ti 上重現 Rap-LI 完整流程，完成 AGNews（15 組）與 PIIDocs（5 組）共 20 組設定（N=200，合計 4,000 筆淨化與攻擊評估），並以本地 Ollama 部署之 llama3.1:8b 評估下游分類準確率（N=50）。結果顯示：在 AGNews（ε=1.0）上，本實作精準重現論文基準（α=0.0 時 EmbInv=21.11% / MaskInf=4.48%，論文為 20.29% / 4.23%；α=1.0 時 16.34% / 2.96%，論文為 15.57% / 2.96%）；在 ε=8.0 下，僅設定 α_ms=0.50 即可達成全反轉總降幅的 72.4%（EmbInv 由 32.42% 降至 20.00%）與 71.4% 的 MaskInf 降幅（7.41% 降至 4.26%），同時保留 51.19 的 ROUGE-L 分數（較全反轉高出 5.52 分），且單筆淨化耗時維持約 0.33 秒，幾乎零額外運算開銷。"
    )
    add_mixed_p(doc, [("關鍵字：", True), ("大型語言模型、區域差分隱私、文字淨化、分數反轉、隱私—效用權衡、個人識別資訊保護", False)])

    add_h1(doc, "第一章　研究背景、動機與研究問題")
    add_h2(doc, "1.1 研究背景")
    add_body_p(doc,
        "大型語言模型透過雲端 API 與對話介面提供強大的資訊抽取、摘要與問答能力。然而，在黑盒雲端推論模式下，提示詞 P = ⟨P_sys ‖ P_usr⟩ 必須傳輸至第三方伺服器。使用者為取得精準回覆，常於動態輸入 P_usr 中填入姓名、聯絡方式、病歷或商業機密等敏感資料（例如三星員工誤將機密程式碼與會議紀錄貼入 ChatGPT 之事件）。在此情境下，需要伺服器協作的同態加密（Homomorphic Encryption）或重新微調模型等技術皆難以直接套用於閉源雲端服務，因此「在使用者本地端先行淨化提示詞」成為更具部署可行性的防禦策略。"
    )
    add_h2(doc, "1.2 原有方法之核心問題")
    add_body_p(doc, "區域差分隱私（LDP）能在無須信任伺服器的前提下提供可證明的數學隱私保證。然而，既有 token-level LDP 文字淨化方法面臨兩項關鍵困境：")
    add_bullet(doc, "效用與隱私的內在衝突（W1）：", "傳統機制對句子中所有詞彙套用相同的隱私預算 ε。若調小 ε 以強化保護，所有普通實詞亦遭過度擾動而破壞語意；若調大 ε 以保留效用，敏感資訊又極易外洩。")
    add_bullet(doc, "高風險資訊洩漏風險（W2）：", "若句子包含 h 個敏感詞彙，至少洩漏一詞的機率為 P_anyleak = 1 − (1 − P_keep)^h。原論文實證指出，即便在 ε=0.1 之嚴格設定下，均勻預算方法（如 CusText+）在 PIIDocs 上的 PII 萃取洩漏率仍可高達 71.74%。")
    add_body_p(doc,
        "IEEE TIFS 2026 發表之 Rap-LI 框架提出風險識別、異質預算分配與分數反轉（Score Reversal）來緩解 W1 與 W2。然檢視其 Stage 2 核心抽樣公式（論文 Eq. 5），Rap-LI 對分數反轉採用完全二元開關：高風險詞（t_i ∈ T_hs）完全反轉（最相似之等價詞獲得最低抽樣分數），中風險詞（t_i ∈ T_ms）完全不反轉（最相似之等價詞仍獲得最高抽樣分數）。"
    )
    add_body_p(doc,
        "這種非黑即白的設計缺乏連續調節空間：在預設設定（AGNews, ε=1.0）下，原版對詞向量反演攻擊（EmbInv）仍有 20.29% 成功率；若直接套用全反轉於中風險詞（論文附錄 Ablation3），雖可將 EmbInv 降至 15.57%、MaskInf 降至 2.96%，卻使下游分類準確率從 78.34% 下降至 75.78%。"
    )
    add_h2(doc, "1.3 本專題之研究問題")
    add_body_p(doc, "為避免同時改動多個模組導致歸因混淆，本專題聚焦於單一核心密碼學機制改進，提出以下三個研究問題：")
    add_bullet(doc, "RQ1（理論正確性）：", "若以連續凸組合權重 α_i ∈ [0, 1] 設計「平滑式分數反轉（Soft Score-Reverse）」，其敏感度上界 Δ(u*_α) 與 Token-level / Sentence-level LDP 保證是否依然嚴格成立？")
    add_bullet(doc, "RQ2（隱私—效用權衡）：", "在不同隱私預算 ε ∈ {0.1, 1.0, 8.0} 與不同資料集（一般新聞 AGNews vs. 高敏感文件 PIIDocs）下，α_ms 如何影響攻擊成功率（EmbInv、MaskInf）與文字品質（BLEU、ROUGE-L、TER）？是否存在優於二元開關的折衷區間？")
    add_bullet(doc, "RQ3（本地 LLM 實用性驗證）：", "在無付費雲端 API 的條件下，利用本地 8B 語言模型（llama3.1:8b）對淨化後文本進行真實推論，是否能觀察到合理的下游任務表現與工程限制？")

    add_h1(doc, "第二章　相關研究與文獻回顧")
    add_body_p(doc, "表 1 彙整本專題參考之主要提示詞隱私保護方法與本專題增強版之定位比較（擴充自原論文 Table II）。")
    add_styled_table(
        doc,
        ["方法名稱", "核心機制說明", "基於 DP", "支援任務", "風險感知", "平滑反轉"],
        [
            ["SanText+ [2]", "於完整詞彙空間依距離執行指數機制抽樣", "✓ (LDP)", "NLU", "✗", "✗"],
            ["CusText+ [3]", "於固定大小 K 之受限候選集執行指數機制抽樣", "✓ (LDP)", "NLU", "✗", "✗"],
            ["InferDPT / RanText [4]", "動態隨機候選空間抽樣＋本地 LLM 去噪", "✓ (LDP)", "NLG", "✗", "✗"],
            ["SnD [5]", "於表示層加入雜訊並搭配訓練式去噪模組", "✓ (d_χ-privacy)", "NLU", "✗", "✗"],
            ["DP-FUSION [6]", "混合輸出機率分布（需伺服器／白盒存取）", "✓ (Rényi DP)", "NLG", "✗", "✗"],
            ["HaS [7] / Kan's [8]", "透過本地模型改寫遮蔽實體並於回覆後還原", "✗", "NLU & NLG", "✗", "✗"],
            ["Rap-LI（原版）[1]", "風險分級＋異質預算＋二元高風險分數反轉", "✓ (ε_(t,t')-LDP)", "NLU & NLG", "✓", "✗ (二元)"],
            ["本專題（Soft Rap-LI）", "保留原框架，將反轉改為連續凸組合 u*_α", "✓ (ε_(t,t')-LDP)", "NLU & NLG", "✓", "✓ (α∈[0,1])"],
        ],
        col_widths_cm=[3.4, 5.7, 2.2, 1.9, 1.4, 1.4],
        font_size=8.8,
        caption="表 1：提示詞隱私保護方法特性比較表",
    )
    add_body_p(doc,
        "與非 DP 改寫法（HaS、Kan's）相比，DP/LDP 類別方法具備可量化之最壞情況不可區分性；與既有均勻預算 LDP 方法（SanText+、CusText+、RanText）相比，Rap-LI 系列透過風險分級實現細粒度保護且免訓練、免去噪（training-free & denoising-free）。本專題則進一步補齊 Rap-LI 在中風險詞反轉強度控制上的空白，提供連續且可證安全的調節維度。"
    )

    add_h1(doc, "第三章　密碼學理論基礎與威脅模型")
    add_h2(doc, "3.1 區域差分隱私與指數機制")
    add_body_p(doc, "隨機化機制 M : X → Y 若對任意相鄰輸入 x ~ x' ∈ X 與任意輸出 y ∈ Y，皆滿足下列不等式，則稱 M 滿足 ε-LDP（ε ≥ 0 越小代表隱私保護越強）：")
    add_equation(doc, "Pr[ M(x) = y ]  ≤  exp(ε) · Pr[ M(x') = y ]", "(1)")
    add_body_p(doc, "指數機制（Exponential Mechanism）給定評分函數 u(x, y) 與有限靈敏度 Δ(u) = max |u(x, y) − u(x', y)|，其輸出 y 的抽樣機率為：")
    add_equation(doc, "Pr[ M_ε^u(x) = y ]  ∝  exp( ε · u(x, y) / (2 · Δ(u)) )", "(2)")
    add_h2(doc, "3.2 威脅模型與核心重建攻擊指標")
    add_body_p(doc, "考慮兩類攻擊者 A = {A_srv, A_api}：雲端服務提供者 A_srv 可直接觀察淨化後提示詞 S̃ = ⟨τ_1, ..., τ_n⟩ 與回覆 R；外部 API 攻擊者 A_api 則透過查詢或推理嘗試還原隱私資訊。本專題直接重現並評估論文中兩項核心的 token 級重建攻擊：")
    add_bullet(doc, "遮罩詞推論攻擊（MaskInf）：", "對淨化序列中的每個詞 τ_i 置換為 [MASK]，使用 bert-base-uncased 預測最可能原詞 t_i* = argmax_t Pr[t | S̃_mask^i]。攻擊成功率定義如下，實驗採用排除停用詞與標點符號之版本（avg_mask_rate_ExpStop）：")
    add_equation(doc, "r_MTIA  =  (1 / n) · Σ_{i=1..n}  I( t_i* = t_i )", "(3)")
    add_bullet(doc, "詞向量反演攻擊（EmbInv）：", "假設攻擊者可存取擾動所使用之詞向量空間 R^θ，對每個淨化詞 τ_i 透過餘弦相似度最近鄰搜尋反推原詞 t_i* = argmax_k cos(w_k, w_{τ_i})，同樣以排除停用詞後之成功率（avg_embExpStop_rate）作為核心隱私指標。")

    add_h1(doc, "第四章　系統架構與平滑式分數反轉設計")
    add_h2(doc, "4.1 原始 Rap-LI 核心流程")
    add_bullet(doc, "Stage 1（風險識別與個人化標註，Algorithm 1）：", "結合 Flair（ner-english-ontonotes-large）與 Presidio（en_core_web_lg）萃取 PII 實體，將 token 劃分為高風險 T_hs、中風險 T_ms 與低風險 T_ls（停用詞、特殊符號、標點，保留不擾動）。風險等級映射為初始預算 ε̂_{t_i}，再以句子平均預算 ε_S = (1/n) Σ ε̂_{t_i} 截斷，得到最終預算 ε_{t_i} = min(ε̂_{t_i}, ε_S)。")
    add_bullet(doc, "Stage 2（風險感知 LDP 文字淨化，Algorithm 2）：", "依指數衰減公式計算候選空間大小 K(ε_i) = K_base + round(A / ε_i^p)（預設 K_base=20, A=100, p=1.2），計算並經 min-max 正規化得到 u(t_i, τ_j) ∈ [0, 1]（由高至低排序），最後透過指數機制抽樣替換詞。")
    add_bullet(doc, "Stage 3（任務感知 Prompt Engineering）：", "提示 LLM 該輸入可能包含擾動雜訊，並要求進行逐步推理（Chain-of-Thought）與結構化 JSON 輸出。")

    add_h2(doc, "4.2 本專題核心修改：Soft Score-Reverse（凸組合評分函數）")
    add_body_p(doc,
        "在設計連續化分數反轉時，一個常見的數學陷阱是採用純溫度縮放（u / T）：由於指數機制需重新除以靈敏度 Δ(u/T) = Δ(u)/T，常數 T 會被分子分母直接約掉；即便不重算靈敏度，也僅等價於將 ε 替換為 ε/T。因此，本專題改以原始正規化分數與反轉分數之凸組合（Convex Combination）取代原版二元開關："
    )
    add_equation(doc, "u*_α(t_i, τ_j)  =  (1 − α_i) · u(t_i, τ_j)  +  α_i · u(t_i, τ_{K−j+1}),    α_i ∈ [0, 1]", "(4)")
    add_bullet(doc, "α_i = 0.0：", "完全退化為原版 Rap-LI 對中風險詞（T_ms）之不反轉行為。")
    add_bullet(doc, "α_i = 1.0：", "完全退化為原版對高風險詞（T_hs）或論文附錄 Ablation3 對中風險詞之完全反轉行為。")
    add_bullet(doc, "0 < α_i < 1：", "連續平滑地壓低高相似等價詞得分尖峰並抬高遠距離候選詞得分。特別在 α_i = 0.5 時，分數呈前後對稱，能大幅削弱最相似候選詞（原詞或大小寫／複數變體）之獨占優勢。")
    add_body_p(doc, "本專題保持 K(ε_i) 公式完全不變，以確保所有實驗差異皆可乾淨歸因於參數 α_i。")

    add_h2(doc, "4.3 形式化敏感度與 LDP 安全性證明")
    add_mixed_p(doc, [("引理 1（敏感度有界性）：", True), ("對任意 α_i ∈ [0, 1]，調整後評分函數 u*_α 仍滿足 u*_α(t, τ) ∈ [0, 1]，且其全域靈敏度 Δ(u*_α) ≤ 1。", False)])
    add_body_p(doc, "證明：原始評分矩陣 U 已透過 min-max 正規化，故所有 u(t, τ) ∈ [0, 1]。因 α ∈ [0, 1]，u*_α(t, τ) 為 [0, 1] 區間內兩數之凸組合（係數皆非負且總和為 1），故必有 0 ≤ u*_α(t, τ) ≤ 1。因此對任意相鄰詞對 t ~ t' ∈ T 與任意候選詞 τ ∈ Γ：")
    add_equation(doc, "Δ(u*_α)  =  max_{t~t', τ∈Γ} | u*_α(t, τ) − u*_α(t', τ) |  ≤  1 − 0  =  1    □", "(5)")

    add_mixed_p(doc, [("定理 1（Token-level ε_(t,t')-LDP 保持性）：", True), ("給定 u*_α（α_t, α_{t'} ∈ [0, 1]）與 Δ(u*_α) = 1，指數機制 M_{ε_t}^{u*_α} 仍嚴格滿足 ε_(t,t')-LDP，其中 ε_(t,t') = (ε_t + ε_{t'}) / 2。", False)])
    add_body_p(doc, "證明：對任意輸出 τ ∈ Γ，將抽樣機率比值分解為兩項 A 與 B：")
    add_equation(doc, "Pr[M(t)=τ] / Pr[M(t')=τ]  =  A · B", "(6)")
    add_body_p(doc, "其中 A = exp(ε_t·u*_α(t,τ)/2) / exp(ε_{t'}·u*_α(t',τ)/2) ≤ exp(ε_t/2)，且因分子每項 ≤ exp(ε_{t'}/2)、分母每項 ≥ exp(0) = 1，故 B = [Σ exp(ε_{t'}·u*_α(t',τ')/2)] / [Σ exp(ε_t·u*_α(t,τ')/2)] ≤ (|Γ|·exp(ε_{t'}/2)) / |Γ| = exp(ε_{t'}/2)。兩者相乘即得：")
    add_equation(doc, "Pr[M_{ε_t}^{u*_α}(t) = τ] / Pr[M_{ε_{t'}}^{u*_α}(t') = τ]  ≤  exp( (ε_t + ε_{t'}) / 2 )    □", "(7)")

    add_mixed_p(doc, [("推論 1（Sentence-level d·ε_S-LDP 保持性）：", True), ("因句子級截斷條件 ε_{t_i} = min(ε̂_{t_i}, ε_S) ≤ ε_S 未被更動，且相鄰句子僅在 d 個非低風險位置 D 相異，依序列相乘（非平行組合）可得：", False)])
    add_equation(doc, "Pr[M(S) = S̃] / Pr[M(S') = S̃]  =  Π_{i∈D} (Pr[M(t_i)=τ_i] / Pr[M(t'_i)=τ_i])  ≤  exp(d · ε_S)    □", "(8)")

    add_h1(doc, "第五章　實作環境、本人貢獻與驗證設計")
    add_h2(doc, "5.1 軟硬體環境")
    add_bullet(doc, "硬體規格：", "Windows 作業系統、NVIDIA GeForce RTX 5060 Ti（16 GB VRAM）。")
    add_bullet(doc, "核心套件：", "Python 3.10、PyTorch 2.11.0+cu128（CUDA: True）、transformers==4.48.0、flair==0.14.0、spacy==3.7.5（en_core_web_lg）、presidio-analyzer==2.2.357、nltk==3.9.1。")
    add_bullet(doc, "本地 LLM 環境：", "Ollama（http://localhost:11434/v1），模型 llama3.1:8b（4.9 GB，OpenAI 相容介面）。")

    add_h2(doc, "5.2 原始專案與本人貢獻界定")
    add_styled_table(
        doc,
        ["檔案／模組", "來源歸屬", "修改／新增內容說明"],
        [
            ["data/、_01pii_detection/、_02risk_assessment/、_04black_llm/", "原專案既有", "保留原作者資料集、NER 偵測、預算映射與系統提示詞"],
            ["args.py", "本人修改", "新增 --soft_reverse_alpha_hs、--soft_reverse_alpha_ms、--max_samples"],
            ["_03dp_noise/noise_adder.py &\nnoise_adder_Attacks.py", "本人修改", "實作 _apply_soft_score_reverse() 凸組合；修復 ablation_5 AttributeError"],
            ["_01pii_detection/flair_detector.py", "本人修改", "加入 TORCH_FORCE_NO_WEIGHTS_ONLY_LOAD 相容 PyTorch 2.6+ 載入 Flair"],
            ["main_Attacks.py", "本人修改", "新增 --max_samples 子集控制與軟反轉檔名前綴避免覆蓋"],
            ["verify_soft_reverse_ldp.py", "本人新增", "30 組 LDP 理論界限與 P_keep(α) 數值驗證腳本"],
            ["analyze_soft_reverse.py", "本人新增", "彙整 20 組 JSON、計算 BLEU/ROUGE-L/TER/耗時並產生 5 張圖表"],
            ["eval_ollama_soft_reverse.py", "本人新增", "串接本地 llama3.1:8b 評估 Accuracy（支援斷點續跑與逾時保護）"],
        ],
        col_widths_cm=[5.2, 2.3, 8.5],
        font_size=8.8,
        caption="表 2：原始開源專案與本人新增／修改模組對照表",
    )

    add_h2(doc, "5.3 資料集與實驗矩陣設計")
    add_bullet(doc, "AGNews（15 組）：", "英文新聞四分類，固定前 N=200 筆。ε_min ∈ {0.1, 1.0, 8.0}（ε_max=8.0）× α_ms ∈ {0.0, 0.25, 0.5, 0.75, 1.0}，α_hs 固定 1.0。")
    add_bullet(doc, "PIIDocs（5 組）：", "含大量 PII 之英文三分類文件，固定前 N=200 筆。ε_min=1.0 × α_ms ∈ {0.0, 0.25, 0.5, 0.75, 1.0}，α_hs 固定 1.0。")
    add_bullet(doc, "下游 LLM 推論驗證：", "對全部 20 組設定之淨化文本前 N=50 筆，以本地 llama3.1:8b 評估分類準確率（Accuracy %）與格式解析失敗數（invalid）。")

    add_h1(doc, "第六章　實驗結果、安全分析與比較")
    add_h2(doc, "6.1 LDP 理論界限數值驗證（Theorem V.1）")
    add_body_p(doc,
        "透過 verify_soft_reverse_ldp.py 對所有 ε_t, ε_{t'} ∈ {0.1, 1.0, 8.0}（含異質配對共 6 組 × 5 種 α = 30 組設定，每組隨機模擬 200 次相鄰候選評分，K=20）進行檢查，全數 30 組皆滿足 max_τ Pr[M(t)=τ]/Pr[M(t')=τ] ≤ exp((ε_t+ε_{t'})/2)。表 3 摘錄同質預算代表結果："
    )
    add_styled_table(
        doc,
        ["ε_t = ε_{t'}", "α", "平均 P_keep ↓", "實測最大比值", "理論上界 exp(ε)", "通過"],
        [
            ["0.10", "0.00", "0.051287", "1.017234", "1.105171", "✓"],
            ["0.10", "0.50", "0.049981", "1.013682", "1.105171", "✓"],
            ["0.10", "1.00", "0.048774", "1.016389", "1.105171", "✓"],
            ["1.00", "0.00", "0.063616", "1.165407", "2.718282", "✓"],
            ["1.00", "0.50", "0.049997", "1.148172", "2.718282", "✓"],
            ["1.00", "1.00", "0.038385", "1.184869", "2.718282", "✓"],
            ["8.00", "0.00", "0.205952", "4.778812", "2980.957987", "✓"],
            ["8.00", "0.25", "0.114345", "3.153556", "2980.957987", "✓"],
            ["8.00", "0.50", "0.049561", "2.790799", "2980.957987", "✓"],
            ["8.00", "0.75", "0.016112", "2.940315", "2980.957987", "✓"],
            ["8.00", "1.00", "0.003788", "5.578885", "2980.957987", "✓"],
        ],
        col_widths_cm=[2.6, 1.8, 2.8, 3.0, 3.8, 2.0],
        font_size=9.0,
        caption="表 3：Soft Score-Reverse LDP 理論界限與 P_keep(α) 數值驗證結果（K=20）",
    )
    add_figure(doc, "results_soft_reverse/fig4_ldp_pkeep_curve.png",
               "圖 1：不同隱私預算 ε 下，平均 Top-1 保留機率 P_keep 隨平滑反轉權重 α 之變化趨勢。", width_cm=12.8)

    add_h2(doc, "6.2 完整實證實驗總表（攻擊指標、文字品質與本地 LLM 推論）")
    master_rows = []
    with open("results_soft_reverse/master_results.csv", encoding="utf-8-sig") as fp:
        for r in csv.DictReader(fp):
            master_rows.append([
                r["dataset"], f"{float(r['epsilon']):.1f}", f"{float(r['alpha_ms']):.2f}",
                f"{float(r['EmbInv_pct']):.2f}", f"{float(r['MaskInf_pct']):.2f}",
                f"{float(r['BLEU']):.2f}", f"{float(r['ROUGE_L']):.2f}", f"{float(r['TER']):.2f}",
                f"{float(r['avg_epsilon_S']):.2f}", f"{float(r['noise_time_s']):.3f}",
                f"{float(r['llama_Acc_pct']):.1f} ({r['llama_invalid']})"
            ])
    add_styled_table(
        doc,
        ["資料集", "ε", "α_ms", "EmbInv%", "MaskInf%", "BLEU", "ROUGE-L", "TER%", "ε_S", "耗時(s)", "Llama Acc%(inv)"],
        master_rows,
        col_widths_cm=[1.5, 0.9, 1.0, 1.5, 1.5, 1.2, 1.5, 1.3, 1.0, 1.4, 2.5],
        font_size=8.0,
        caption="表 4：20 組完整實測結果總表（攻擊與文字品質 N=200；Llama 3.1 8B Accuracy N=50）",
    )

    add_figure(doc, "results_soft_reverse/fig1_agnews_attacks_vs_alpha.png",
               "圖 2：AGNews 資料集（N=200）在不同 ε 與 α_ms 下之 EmbInv 與 MaskInf 攻擊成功率變化。", width_cm=15.6)
    add_figure(doc, "results_soft_reverse/fig2_agnews_quality_vs_alpha.png",
               "圖 3：AGNews 資料集（N=200）在不同 ε 與 α_ms 下之文字品質指標（ROUGE-L 與 BLEU）變化。", width_cm=15.6)
    add_figure(doc, "results_soft_reverse/fig3_piidocs_tradeoff.png",
               "圖 4：高敏感資料集 PIIDocs（N=200, ε=1.0）上之攻擊成功率與文字品質權衡曲線。", width_cm=15.6)
    add_figure(doc, "results_soft_reverse/fig5_llama31_accuracy_vs_alpha.png",
               "圖 5：本地 Ollama（llama3.1:8b, N=50）在淨化後文本上之真實下游分類準確率變化。", width_cm=15.6)

    add_h2(doc, "6.3 與原論文基準之對照及深度分析")
    add_bullet(doc, "精準重現原論文基準：", "在 AGNews（ε=1.0）上，本實作重現之 α_ms=0.0 為 EmbInv=21.11% / MaskInf=4.48%（論文 Ours：20.29% / 4.23%）；α_ms=1.0 為 EmbInv=16.34% / MaskInf=2.96%（論文 Ablation3：15.57% / 2.96%），證實本專題忠實還原演算法。")
    add_bullet(doc, "顯著的遞減邊際效應與最佳折衷點：", "在 AGNews（ε=8.0）中，EmbInv 由 α=0.0 降至 1.0 共下降 17.15 個百分點（32.42% → 15.27%）；而僅調至 α=0.50 就已貢獻 72.4% 的降幅（32.42% → 20.00%），MaskInf 亦貢獻 71.4% 降幅（7.41% → 4.26%），同時 ROUGE-L 仍維持 51.19（較全反轉高出 5.52 分）。顯示 α_ms ∈ [0.25, 0.50] 是極具性價比的折衷區間。")
    add_bullet(doc, "高敏感資料集 PIIDocs 驗證：", "隨 α_ms 由 0.00 增至 1.00，EmbInv 由 28.61% 單調下降至 26.83%，ROUGE-L 僅微降 2.48 分（60.38 → 57.90）。因 PIIDocs 含較多高風險 PII（已由 α_hs=1.0 保護），中風險 α_ms 的邊際幅度自然較 AGNews 小，符合預期。")
    add_bullet(doc, "本地 llama3.1:8b 推論觀察：", "在 PIIDocs（ε=1.0）上 α_ms=0.50 取得最高準確率 76.0% 且格式錯誤最少（inv=2）。在 AGNews 上因樣本數較小（N=50，單題即影響 ±2%）且 8B 模型受 max_tokens=320 截斷影響（inv 介於 0–10），故本報告誠實地將 N=200 之攻擊與文字品質指標作為主要量化結論，將 llama3.1:8b 視為真實部署情境之輔助驗證。")
    add_bullet(doc, "零額外延遲開銷：", "全部 20 組設定之單筆淨化耗時穩定落在 0.32–0.39 秒（AGNews 皆約 0.33–0.35 秒），遠低於本地 LLM 推論耗時（3.3–5.3 秒），表示 Soft Score-Reverse 幾乎不增加系統延遲。")

    add_h2(doc, "6.4 安全性結論界定（必區分項目）")
    add_bullet(doc, "已證明具備之安全性（Provable Security）：", "在固定候選集 Γ 與正規化評分 u ∈ [0, 1] 前提下，Soft Score-Reverse 經引理 1 與定理 1 嚴格證明滿足 Token-level ε_(t,t')-LDP 與 Sentence-level d·ε_S-LDP（並經 30 組數值抽查全數通過），此保證不依賴特定攻擊者演算法。")
    add_bullet(doc, "僅屬功能測試通過之部分（Empirical Verification）：", "EmbInv、MaskInf 成功率下降、BLEU/ROUGE-L 保留及 llama3.1:8b 準確率皆屬特定資料集與攻擊模型下的實證結果，不代表「對所有未來攻擊皆絕對安全」；且前置 PII 識別仍受限於 NER 模型召回率。")

    add_h1(doc, "第七章　討論與限制")
    add_bullet(doc, "樣本數與模型規模限制：", "受限於個人電腦算力與時間，本專題採用固定子集（淨化與攻擊 N=200、本地 LLM N=50），相較原論文使用 AGNews 全集（7,600 筆）與 GPT-3.5-Turbo，仍存在抽樣誤差與本地 8B 模型格式遵循度差異。")
    add_bullet(doc, "多輪對話預算累積問題：", "Theorem V.2 針對單一提示詞提供 d·ε_S-LDP 保證；在實際多輪聊天情境中，跨輪累積觀察會使總隱私損耗依序列組合定理遞增。")
    add_bullet(doc, "詞彙與任務範圍：", "本專題主要量化驗證英文分類資料集（AGNews、PIIDocs），未來可延伸至中文資料集（SpamEmail）與生成式摘要任務（SAMSum）。")
    add_bullet(doc, "語意連貫性損失：", "當 α_ms 趨近 1.0 時，TER 上升至 53–55%，超過半數詞彙遭置換，可能影響需要精準詞彙之生成任務。")

    add_h1(doc, "第八章　結論與未來工作")
    add_body_p(doc,
        "本專題針對 IEEE TIFS 2026 發表之 Rap-LI 框架中「二元分數反轉開關缺乏連續調節彈性」之限制，提出並實作平滑式分數反轉（Soft Score-Reverse）凸組合機制。透過嚴格數學推導證明其保留原有 Token-level ε_(t,t')-LDP 與 Sentence-level d·ε_S-LDP 安全性保證，並完成 30 組理論界限數值驗證、20 組（4,000 筆）攻擊與文字品質實驗及 20 組本地 llama3.1:8b 推論驗證。實驗證明，Soft Score-Reverse 不增加運算延遲，且在 ε=8.0 等重視效用之設定下，僅以 α_ms=0.50 即可取得全反轉超過 70% 之抗攻擊效益，同時顯著保留較佳文字品質，成功在「完全不反轉」與「完全反轉」間建立可依應用場景動態調整的連續光譜。"
    )
    add_body_p(doc,
        "未來工作可朝三個方向延伸：(1) 設計依據詞頻或語意敏感度自動決定個別 α_i 之自適應規則；(2) 整合多輪對話隱私預算追蹤器（Privacy Budget Accountant），監控並限制跨輪累積之 ε_total；(3) 擴大樣本數至全資料集並評估中文與生成式摘要任務。"
    )

    add_h1(doc, "參考文獻與學術倫理聲明")
    refs = [
        "[1] Z. Liu, Z. Wang, T. Zhou, Y. Tang, Y. Luo, and Z. Cai, \"Risk-Aware Privacy Preservation for LLM Inference,\" IEEE Trans. Inf. Forensics Secur., Feb. 2026. (GitHub: https://github.com/Cristliu/RapLI)",
        "[2] X. Yue et al., \"Differential privacy for text analytics via natural text sanitization (SanText),\" Findings ACL-IJCNLP, 2021.",
        "[3] H. Chen et al., \"A customized text sanitization mechanism with differential privacy (CusText),\" Findings ACL, 2023.",
        "[4] M. Tong et al., \"InferDPT: Privacy-preserving inference for black-box large language models,\" IEEE Trans. Dependable Secure Comput., 2025.",
        "[5] P. Mai et al., \"Split-and-denoise: Protect large language model inference with local differential privacy (SnD),\" ICML, 2024.",
        "[6] R. Thareja et al., \"DP-FUSION: Token-level differentially private inference for large language models,\" arXiv:2507.04531, 2025.",
        "[7] Y. Chen et al., \"Hide and seek (HaS): A lightweight framework for prompt privacy protection,\" arXiv:2309.03057, 2023.",
        "[8] Z. Kan et al., \"Protecting user privacy in remote conversational systems,\" arXiv:2306.08223, 2023.",
    ]
    for r in refs:
        add_body_p(doc, r, space_after=2, size_pt=10.5)

    add_h2(doc, "學術倫理、開源來源與 AI 協助聲明")
    add_bullet(doc, "開源程式來源：", "本專題修改自 https://github.com/Cristliu/RapLI，僅針對 Soft Score-Reverse 核心抽樣、相容性修復、理論驗證腳本、本地 Ollama 評估與分析繪圖進行新增與修改，所有差異已於表 2 與 GitHub README.md 中清楚標示。")
    add_bullet(doc, "資料與金鑰安全衛生：", "本專案與儲存庫未包含任何真實私鑰、付費 API Key、密碼或未授權公開之個人資料；本地推論使用 Ollama llama3.1:8b。")
    add_bullet(doc, "AI 工具協助揭露：", "本專題於程式除錯、相容性排查、分析繪圖腳本撰寫與報告文字排版過程中，使用 AI 程式碼助理輔助；所有實驗數據皆由本人於本機 RTX 5060 Ti 實際執行取得並核對。")

    out_path = os.path.abspath(os.path.join("..", "RapLI_Final_Report_zhTW.docx"))
    doc.save(out_path)
    print(f"Successfully generated: {out_path}")

if __name__ == "__main__":
    main()
