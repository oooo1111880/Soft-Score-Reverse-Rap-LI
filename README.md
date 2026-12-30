# Rap-LI 風險感知差分隱私增強：平滑式分數反轉（Soft Score-Reverse）

> **高等密碼學（Advanced Cryptography）期末專題 GitHub 儲存庫**  
> 本儲存庫修改自 [Cristliu/RapLI](https://github.com/Cristliu/RapLI)（IEEE TIFS, Feb. 2026）。  
> - **PDF 技術報告連結：** `[提交前填入報告 PDF 或雲端連結]`  
> - **5 分鐘成果展示影片連結：** `[提交前填入 YouTube 不公開影片連結]`

---

## 1. 研究目的與參考論文

- **參考論文：** Zhihuang Liu, Zhangdong Wang, Tongqing Zhou, Yonghao Tang, Yuchuan Luo, and Zhiping Cai, *"Risk-Aware Privacy Preservation for LLM Inference,"* *IEEE Transactions on Information Forensics and Security (TIFS)*, Feb. 2026.
- **原始開源專案：** https://github.com/Cristliu/RapLI
- **研究目的：** 原版 Rap-LI 在 Stage 2 分數反轉（Score Reversal）採用「二元開關」——高風險詞（$T_{\text{hs}}$）完全反轉、中風險詞（$T_{\text{ms}}$）完全不反轉，導致中風險詞於詞向量反演攻擊（`EmbInv`）下仍有暴露風險，而若對中風險詞套用全反轉（論文附錄 `Ablation3`）又易造成語意扭曲。本專題提出連續可調之 **平滑式分數反轉（Soft Score-Reverse）** 凸組合評分函數，在不更動 $K(\epsilon_i)$ 且不增加淨化延遲的前提下，嚴格保留原論文 LDP 安全性保證並提供更細粒度的隱私—效用折衷控制。

---

## 2. 本人貢獻與原專案界定

| 檔案／目錄 | 來源歸屬 | 說明 |
| :--- | :---: | :--- |
| `data/`、`_01pii_detection/`（Flair 載入旗標除外）、`_02risk_assessment/`、`_04black_llm/`、`baseline/`、`Privacy_Analysis/`、`intermediate_metrics_Analysis/`、`interactive_demo/` | **原專案既有** | 保留原作者資料集、風險識別、預算映射、基準法與系統提示詞 |
| `args.py` | **本人修改** | 新增 `--soft_reverse_alpha_hs`（預設 `1.0`）、`--soft_reverse_alpha_ms`（預設 `0.0`）與 `--max_samples` 參數 |
| `_03dp_noise/noise_adder.py` | **本人修改** | 新增 `_apply_soft_score_reverse()` 凸組合評分函數，取代單筆與批次抽樣之二元 `sim_scores[::-1]`，並修復 `ablation_5` `AttributeError` |
| `_03dp_noise/noise_adder_Attacks.py` | **本人修改** | 同步套用 Soft Score-Reverse 凸組合公式，並修復 `ablation_5` `AttributeError` |
| `_01pii_detection/flair_detector.py` | **本人修改** | 加入 `TORCH_FORCE_NO_WEIGHTS_ONLY_LOAD=1`，修復 PyTorch 2.6+ 載入 Flair 0.14.0 權重失敗之相容問題 |
| `main_Attacks.py` | **本人修改** | 新增 `--max_samples` 子集測試控制，並於輸出檔名加入 `softrev_hs{hs}_ms{ms}_` 前綴避免不同 $\alpha$ 實驗互相覆蓋 |
| `verify_soft_reverse_ldp.py` | **本人新增** | 30 組 Token-level $\epsilon_{(t,t')}$-LDP 理論界限與 $P_{\text{keep}}(\alpha)$ 數值驗證腳本（輸出 `soft_reverse_ldp_verification.csv`） |
| `analyze_soft_reverse.py` | **本人新增** | 彙整 20 組 JSON 結果，計算 `BLEU` / `ROUGE-L` / `TER` / 耗時並自動產生 5 張分析圖表 |
| `eval_ollama_soft_reverse.py` | **本人新增** | 串接本地 Ollama（`llama3.1:8b`）評估淨化文本下游準確率（支援斷點續跑、`max_tokens=320`、`timeout=60`） |
| `results_soft_reverse/` | **本人新增** | 完整實驗數據 CSV 與 5 張高解析分析圖表（與報告及影片一致） |

---

## 3. 核心方法：Soft Score-Reverse

針對候選詞正規化相似度分數 $u(t_i, \tau_j^{(i)}) \in [0, 1]$，以凸組合取代原本的非黑即白反轉：

$$u^*_{\alpha}(t_i, \tau_j^{(i)}) = (1 - \alpha_i)\,u(t_i, \tau_j^{(i)}) + \alpha_i\,u(t_i, \tau_{K - j + 1}^{(i)}), \quad \alpha_i \in [0, 1]$$

- $\alpha_i = 0.0$：退化為原版 Rap-LI（$T_{\text{ms}}$ 不反轉）
- $\alpha_i = 1.0$：退化為原版 $T_{\text{hs}}$ 或論文附錄 `Ablation3`（全反轉）
- $0 < \alpha_i < 1$：連續平滑壓低高相似等價詞得分尖峰
- **形式化安全性：** 因凸組合仍落在 $[0, 1]$，故敏感度上界維持 $\Delta(u^*_\alpha) \le 1$，嚴格保留 Theorem V.1（Token-level $\epsilon_{(t,t')}$-LDP）與 Theorem V.2（Sentence-level $d \cdot \epsilon_S$-LDP）。

---

## 4. 執行環境與安裝

- **實測硬體：** Windows、NVIDIA GeForce RTX 5060 Ti（16 GB VRAM）
- **語言與主要套件版本：** Python `3.10`、`torch==2.11.0+cu128`（`CUDA: True`）、`transformers==4.48.0`、`flair==0.14.0`、`spacy==3.7.5`（`en_core_web_lg`）、`presidio-analyzer==2.2.357`、`datasets==3.1.0`、`nltk==3.9.1`、`openai==1.60.2`、`pandas==2.2.3`、`tiktoken==0.8.0`、`sentence-transformers==3.3.1`
- **本地 LLM：** Ollama（`http://localhost:11434/v1`），模型 `llama3.1:8b`

```powershell
# 1. 安裝 PyTorch (RTX 50 系列需 cu128)
python -m pip install torch --index-url https://download.pytorch.org/whl/cu128

# 2. 安裝 NLP 與評估套件（避免覆蓋 torch）
python -m pip install "transformers==4.48.0" "datasets==3.1.0" "nltk==3.9.1" "openai==1.60.2" "pandas==2.2.3" "tiktoken==0.8.0" "sentence-transformers==3.3.1"
python -m pip install "flair==0.14.0" "presidio-analyzer==2.2.357" "spacy>=3.7,<3.8"
python -m spacy download en_core_web_lg
python -c "import nltk; nltk.download('stopwords')"

# 3. (選用) 本地 LLM 推論用 Ollama
ollama pull llama3.1:8b
```

---

## 5. 執行與驗證指令

### (a) LDP 理論界限數值驗證（免 GPU / 免 API）
```powershell
python verify_soft_reverse_ldp.py
```
- **預期輸出：** `All 30 configurations passed Theorem V.1 bound: True`
- **結果檔案：** `soft_reverse_ldp_verification.csv`

### (b) 攻擊評估與文字淨化（`AGNews` 15 組 + `PIIDocs` 5 組，每組 `N=200`）
```powershell
# AGNews (3 eps x 5 alpha)
foreach ($eps in @(0.1, 1.0, 8.0)) {
    foreach ($a in @(0.0, 0.25, 0.5, 0.75, 1.0)) {
        python main_Attacks.py --task topic_classification --dataset ag_news --epsilon $eps --soft_reverse_alpha_ms $a --max_samples 200
    }
}

# PIIDocs (1 eps x 5 alpha)
foreach ($a in @(0.0, 0.25, 0.5, 0.75, 1.0)) {
    python main_Attacks.py --task piidocs_classification --dataset piidocs --epsilon 1.0 --soft_reverse_alpha_ms $a --max_samples 200
}
```
- **測試輸入：** 內建 `data/topic_classification/ag_news/test.tsv`、`data/piidocs_classification/piidocs/piidocs.tsv`
- **輸出位置：** `NoiseResults_AttackResults/`

### (c) 彙整數據與產生圖表
```powershell
python analyze_soft_reverse.py
```
- **輸出位置：** `results_soft_reverse/summary.csv` 與 `fig1`–`fig4`

### (d) 本地 Ollama `llama3.1:8b` 下游準確率評估（`N=50`）
```powershell
python eval_ollama_soft_reverse.py --max_samples 50
```
- **輸出位置：** `results_soft_reverse/ollama_llama31_8b_accuracy.csv`

---

## 6. 主要實驗成果摘要

完整 20 列數據見 [`results_soft_reverse/master_results.csv`](results_soft_reverse/master_results.csv)。

| 資料集 | $\epsilon$ | $\alpha_{ms}$ | `EmbInv%` ↓ | `MaskInf%` ↓ | `BLEU` ↑ | `ROUGE-L` ↑ | `TER%` ↓ | 淨化耗時 (s) | `llama3.1:8b Acc%` (`inv`) |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| `ag_news` | `1.0` | `0.00`（原版） | `21.11` | `4.48` | `16.67` | `52.40` | `47.90` | `0.336` | `56.0` (1) |
| `ag_news` | `1.0` | `0.50`（Soft） | `17.84` | `3.57` | `12.47` | `48.68` | `51.53` | `0.337` | `52.0` (4) |
| `ag_news` | `1.0` | `1.00`（Ablation3） | `16.34` | `2.96` | `10.89` | `46.84` | `53.36` | `0.337` | `44.0` (6) |
| `ag_news` | `8.0` | `0.00`（原版） | `32.42` | `7.41` | `34.51` | `65.83` | `34.33` | `0.332` | `54.0` (1) |
| `ag_news` | `8.0` | `0.25`（Soft） | `25.57` | `5.74` | `22.85` | `57.62` | `42.58` | `0.339` | `48.0` (3) |
| `ag_news` | `8.0` | `0.50`（Soft） | **`20.00`** | **`4.26`** | `15.30` | **`51.19`** | `49.05` | `0.333` | `52.0` (1) |
| `ag_news` | `8.0` | `1.00`（Ablation3） | `15.27` | `3.00` | `10.11` | `45.67` | `54.56` | `0.335` | `56.0` (7) |
| `piidocs` | `1.0` | `0.00`（原版） | `28.61` | `1.60` | `22.41` | `60.38` | `39.72` | `0.322` | `64.0` (12) |
| `piidocs` | `1.0` | `0.50`（Soft） | `27.41` | `1.33` | `20.39` | `58.66` | `41.47` | `0.361` | **`76.0` (2)** |
| `piidocs` | `1.0` | `1.00`（Ablation3） | `26.83` | `1.27` | `19.36` | `57.90` | `42.24` | `0.387` | `64.0` (7) |

**重點結論：**
- **與論文一致：** `ag_news` ($\epsilon=1.0$) 重現結果（$\alpha=0.0$: `21.11% / 4.48%`；$\alpha=1.0$: `16.34% / 2.96%`）貼近論文 Table A.III。
- **最佳折衷點：** `ag_news` ($\epsilon=8.0$) 僅調至 $\alpha_{ms}=0.50$ 即達成全反轉 **72.4%** 的 `EmbInv` 降幅與 **71.4%** 的 `MaskInf` 降幅，同時保留 `51.19` 的 `ROUGE-L` 且**無額外淨化延遲**。
- **安全性區分：** Token-level $\epsilon_{(t,t')}$-LDP 與 Sentence-level $d \cdot \epsilon_S$-LDP 屬於**已證明之形式化安全性**；`EmbInv` / `MaskInf` / `llama3.1:8b` 測試結果則屬於特定資料集與攻擊模型下的**實證功能驗證**。

---

## 7. 限制與學術倫理

- **樣本數與模型限制：** 淨化與攻擊評估採固定子集 `N=200`，本地 `llama3.1:8b` 推論採 `N=50`（含 `max_tokens=320` 截斷導致之少量 `invalid` 輸出）。
- **單輪分析：** Theorem V.2 針對單句提供保證，多輪對話需另行追蹤序列組合累積預算。
- **金鑰與資料安全：** 本儲存庫不包含任何真實私鑰、付費 API Key 或未授權個人資料。
- **AI 工具協助揭露：** 開發過程中曾使用 Gemini 進行提問、程式除錯、圖表生成與報告潤稿；所有實驗數據均於本機實際執行產生。
