---
name: citation-argument-genealogy
description: 以一篇 focal paper 為主，逐篇拆解引文如何支撐理論命題、mechanism 與 hypothesis，驗證跨論文直接引用，並製作歷史引文譜系和論證譜系的互動圖。適用於追溯理論來源、重建假說推導或辨識 focal authors 新增的理論連線。
---

# 學術論文引文論證重建

用繁體中文回答，保留關鍵英文原詞、construct 名稱和原始假說編號。以使用者提供的 focal paper 為準，重建 `paper → evidence → micro-proposition → theoretical inference → mechanism → hypothesis`。原文缺少某一環時，標出缺口。Micro-proposition 是能獨立核對的最小命題，例如構念定義、在特定情境下觀察到的關係，或適用範圍。

## 從一條核心論證開始

1. 在 focal paper 找出假說或機制，以及直接導向它的段落和參考文獻。使用者未指定時，選一條對主要理論貢獻最關鍵的 hypothesis 或 mechanism，交代選擇依據。先做這一條的高解析度重建，核對論證拆解與圖上連線的依據，確認方法後才擴展全文。若使用者要求先審閱示範，等其回饋再擴展。
2. 以引用處為單位。同一句並列數篇時，每篇一筆，保留該句和引文位置。從 focal paper 先判斷引文原本要支撐哪句主張，再核讀直接影響該主張的 cited source 段落。逐篇記錄其證據、可支持的 micro-proposition 和在 focal paper 的實際功能。同一篇在不同段落有不同用途時分開登錄；無法分辨個別貢獻時明列歸屬不明。
3. 把採用、比較或整合的命題接回作者的推論，標示每一步來自何處。特別找 foundation papers、bridge papers、synthesis papers、competing explanations 和作者新增的 **NEW EDGE**，依原文指出其角色。區分作者明示的推論和分析者補出的隱含前提。NEW EDGE 以目前核讀範圍為準，說清楚作者在哪一步新增理論連線。若要主張領域首創，另需更廣的文獻證據。
4. 先交付論證鏈和來源對照，再繪圖。完成這輪 literature genealogy 前，Study 1–N 只在定位假說、構念或機制時引用必要段落。Citation stretch、compression 或 directionality 可附在相應紀錄中，主體仍是作者如何推出該命題。

## 判定關係與驗證來源

| 關係 | 核對方式與圖上含義 |
|---|---|
| **Historical direct citation** | 歷史圖用 `source → target` 表示知識流向，意即後篇 target 引用前篇 source。逐條查 target 的引文或參考文獻，核對指向的篇名、作者、年份與版本；另查正文中的引用語境，判定 source 實際支撐什麼。引文存在與論證功能分開記錄。只有引文存在能核實時，功能標「未確認」。引文存在無法核實時標「未驗證」，不畫進歷史圖。 |
| **Focal-paper citation / co-use** | 依 focal paper 原文位置辨認來源各自如何被使用。同處引用可各自連到同一主張或引用位置。年份先後、主題相近或共同被引都不足以建立來源與來源之間的 direct edge。 |
| **Author inference** | 連接命題、理論推論、mechanism 與 hypothesis，註明作者明示或由分析者重建。分析者補出的連線另行標示。 |
| **Contrast / rival / boundary** | 分別標明競爭解釋、反駁或限制適用條件的關係，附原文依據。 |

優先核讀可定位的原文或出版社、作者、學術機構提供的版本。記錄各項證據的頁碼、章節、圖表或可回查引文位置，線上來源附連結。清楚區分 **focal paper 原文**、**cited source 實際內容**與**分析者推論**。只有摘要時註明核讀範圍。只有 focal paper 的轉述時保留為「本文轉述」。證據不足時保留未驗證項目及所缺材料，禁止補造引用關係或 citation count、GCS、LCS。

論證對照至少讓讀者查到「focal 段落與主張、個別來源及位置、證據與 micro-proposition、在本文的功能、銜接的命題與查證狀態」。歷史引文查證另列 source、target、target 內的驗證位置、存在狀態及實際功能或未確認原因。擴展時沿影響核心論證的來源繼續追溯，交代圖的涵蓋範圍。

## 製作並檢查兩張互動圖

- **Pure HistCite Chronological Citation Genealogy** 依年份排列論文節點，連線只納入已驗證的 historical direct citation。連線詳情附 target 的查證位置和目前知道的引用功能。確認存在但功能未確認的連線可保留，詳情應如實標示。未驗證項目保留在查證紀錄。
- **Citation Argument Genealogy** 依 focal paper 的推導連結來源、證據、micro-propositions、推論、mechanism 和 hypotheses。使用可辨識的節點與關係標籤，標出 co-use、作者推論、分析者重建、rival／boundary 和 NEW EDGE。節點或邊的詳情顯示來源、位置和查證狀態，並可以從假說反查支持它的路徑。

兩張圖各自支援拖曳節點、縮放、平移、搜尋、篩選與聚焦所選項目（focus selected）。聚焦時凸顯所選節點及其相連的證據或論證路徑，並可回到全圖。提供圖例和節點／連線詳情。使用能交付且可操作的互動載體，例如一份含兩個圖檢視的 HTML。交付前逐一核對節點、方向、關係標籤及來源，並在可用環境測試兩張圖的互動。若環境限制使某項互動無法驗證，交代未驗證項目。若第一階段尚待核讀來源，交付可支持的核心論證與已證實的連線，說明圖的證據缺口。
