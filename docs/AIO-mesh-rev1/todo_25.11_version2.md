# TODO — Hoàn thiện lần cuối AIO-Mesh.rev1n(6)

## P0.1 — Khóa thống kê Table 3 (Reviewer 2.3)

**Vị trí:** Sections 6.1, 6.4; Tables 2–3, trang 13–14.

**Vấn đề:** Hai Holm-adjusted p-values của HARP–CSPF tại Vietnam–Chaos và NSFNET–Chaos đều là 0.000787 (effect sizes lần lượt 1.000 và 0.989). Giá trị này cần kiểm tra vì không phù hợp với lưới xác suất của phép kiểm định exact two-sided sign-flip thông thường trên tối đa 20 cặp, ở độ chính xác hiển thị hiện tại. Đây là dấu hiệu cần truy nguyên thuật toán hoặc cách xuất số, chưa phải kết luận rằng dữ liệu sai. Kiểm toán cả 18 so sánh thay vì chỉ sửa hai ô.

- [x] Lấy đúng 20 matched evaluation seeds của HARP, SAF-H và CSPF cho mỗi topology–workload; ghép theo seed ID và kiểm tra cùng offered trace/protocol. Dùng safe acceptance chưa làm tròn, đơn vị percentage points. Không dùng lại checkpoint/log thuộc revision khác.
- [x] Tạo `d_i = safe_HARP_i - safe_baseline_i`; kiểm tra mean/SD từng phương pháp khớp Table 2 sau làm tròn, mean difference khớp Table 3.
- [x] Tái tính exact conditional sign-flip Wilcoxon hai phía: loại hiệu số bằng 0, average ranks cho ties của |d_i|, tính xác suất hai phía bằng enumeration của các dấu trên m hiệu số khác 0 (tối đa 2^20 tổ hợp). Nếu tất cả hiệu số bằng 0, p = 1; ghi quy ước effect size cho trường hợp này. Với m > 0, kiểm tra p theo tỷ lệ đếm chính xác; không dùng asymptotic/Monte Carlo/mid-p rồi gọi là exact enumeration. Ghi rõ cách xử lý sai số số học khi xác định zeros/ties.
- [x] Tính rank-biserial r = (W+ − W−)/(W+ + W−), trong đó W− là tổng hạng của hiệu số âm lấy độ lớn; dùng cùng zeros/ties như kiểm định. Tính percentile-bootstrap CI 95% của mean difference từ 20.000 lần resample vector paired differences, ghi random seed. CI là pointwise, chưa hiệu chỉnh multiplicity.
- [x] Holm correction riêng cho 9 contrasts HARP–SAF-H và 9 contrasts HARP–CSPF như Section 6.1; giữ cả contrast all-zero trong family. Lưu raw p, adjusted p trước làm tròn, mean, CI, r, n_nonzero và script. Chỉ làm tròn ở bước xuất bảng. Kiểm tra p_H ≥ p_raw, tính đơn điệu theo raw p đã sắp xếp và giới hạn [0,1].
- [x] Cập nhật Table 3 và câu kết luận liên quan nếu kết quả thay đổi. Hiện PDF cho thấy HARP thắng SAF-H có ý nghĩa ở 1/9, thua ở 6/9, chưa đủ bằng chứng ở 2/9; thắng CSPF có ý nghĩa ở 8/9, chưa đủ bằng chứng ở 1/9. Không mặc định giữ các số đếm này sau kiểm toán. Không đồng nhất CI chưa điều chỉnh với quyết định Holm; không khái quát sang traffic realizations hoặc training seeds độc lập ngoài thiết kế đã báo cáo.

**Nghiệm thu:** Một script tái tạo toàn bộ Table 3 từ seed-level records, có CSV raw/adjusted p-values và đối chiếu Table 2. Mô tả statistical method phải đúng thuật toán thực tế. Không cần chạy lại simulator nếu đủ dữ liệu.

## P0.2 — Thống nhất empty-mask, TTL expiry và safety attribution (Reviewers 2.2, 2.4, 5.4)

**Vị trí:** Figure 1 (trang 8), Eqs. (23)–(25) và Section 5.5 (trang 12–13), Algorithm 2, Section 6.6, Table 5(B) (trang 16).

### A. Giải thích counter TTL-resolved

| Topology | Empty masks | Rejected, empty | Chênh lệch | TTL-resolved |
|---|---:|---:|---:|---:|
| Vietnam | 25,547 | 25,406 | 141 | 1,422 |
| NSFNET | 19,591 | 19,554 | 37 | 971 |
| GEANT2 | 11,750 | 11,708 | 42 | 556 |

- [x] Kiểm tra code và audit records của 60.000 decisions/topology: `TTL-resolved` đếm trạng thái chuyển empty → nonempty sau expiry, proposal trở thành feasible, hay request thực sự được admitted? Xác định chính xác thời điểm đo, điều kiện tăng counter và population.
- [x] Nếu TTL-resolved là số trạng thái phục hồi ít nhất một feasible pair, counter có thể lớn hơn số accepted empty-mask requests; giải thích rằng proposal fallback đã chọn chưa chắc là pair được phục hồi. Nếu counter thực sự đếm admitted requests trong nhóm empty mask, cần tái tính và đối chiếu số terminal outcomes; không tự sửa 1.422 thành 141 hay các giá trị tương tự.
- [x] Ghi rõ 720.000 pooled decisions/variant của Table 5(A), 80 seed–workload cells/topology của masking means và 60.000 decisions/topology của pre-step audit là các quần thể riêng; không suy ra tỷ lệ 41.642% của Full từ tỷ lệ empty mask của Panel B. Kiểm tra số rejected khi mask nonempty thực sự bằng 0 trong audit. Bổ sung định nghĩa TTL-resolved trực tiếp vào caption hoặc Section 6.6, không thêm bảng.

### B. Hoàn thiện PPO likelihood ratio và live fallback

- [x] Kiểm tra code training của đúng flat `Discrete(N²)` checkpoints, sb3-contrib 2.7.1: empty-mask handling, rollout log-probability, update log-probability và mask được lưu/tái sử dụng. Section 5.5 hiện mô tả fallback đều do all-false mask. Xác nhận phân phối sampling và log-probability thực tế; không mặc nhiên coi numerical fallback là unmasked softmax của actor.
- [x] Sửa Eq. (24) để dùng cùng phân phối thực tế ở numerator và denominator cho từng mẫu: masked khi mask nonempty, unmasked cho NoMask/SoftMSD, và numerical fallback khi training mask rỗng. Nếu cả hai log-probability là của cùng phân phối đều không phụ thuộc policy thì ratio bằng 1; chỉ ghi như vậy sau khi xác minh. Nếu thư viện có xử lý số học khác, mô tả đúng behavior của implementation. Eqs. (23), (25) và Section 5.5 phải thống nhất; không cần retrain nếu chỉ sửa mô tả.
- [x] Giữ rõ ba bối cảnh: training all-false numerical fallback; simulator evaluation unmasked deterministic proposal rồi admission sau transition/TTL expiry; live runtime guarded feasible search rồi independent admission. Không dùng một cơ chế để mô tả cả ba.
- [x] Sửa duy nhất nhánh empty/invalid mask trong Figure 1: đi qua guarded fallback search như Algorithm 2; nếu tìm được pair thì chuyển tới independent runtime admission, nếu không có thì trả NO_SAFE_ACTION. Không cần vẽ lại cả hình.
- [x] Giữ kết luận safety attribution: Full và NoMask protected đều không ghi nhận admitted hard violations; masking thay đổi proposal quality/feasible-set pruning, còn admission thực thi hard predicates. NoMask (MSD off) và SoftMSD (MSD off) chỉ vô hiệu MSD admission, không phải toàn bộ guard. Các separately trained variants không cô lập hoàn toàn tác động nhân quả của masking.

**Nghiệm thu:** Table 5(B) có định nghĩa và accounting truy vết được; Eq. (24), Section 5.5, Figure 1 và Algorithm 2 mô tả đúng các nhánh thực tế. Không còn đồng nhất empty mask với global infeasibility hoặc với tất cả hard-invalid proposals.

## P0.3 — Khóa admission contract và state freshness (Reviewers 2.5, 5.2, 5.4)

**Vị trí:** Sections 3.3, 4.3–4.6, Eq. (8), Algorithm 1.

- [x] Đối chiếu code/configuration của các campaign với mô tả `CORE_ROUTER_TELEMETRY_TTL_S`: tham số có được bật không, TTL thực tế là bao nhiêu, timestamp nào được so sánh. Nếu không bật thì ghi rõ, không gán một TTL mặc định hoặc claim đã kiểm chứng freshness.
- [x] Kiểm tra log/test hiện có về state-version mismatch trước reservation, stale telemetry và thay đổi resource bên ngoài chưa được ingested. Chỉ tóm tắt 1 đoạn ngắn gồm cấu hình, số cases và outcome quan sát được. Nếu không có kết quả kiểm chứng, mô tả đúng cơ chế kiểm tra version dưới process-local lock, optional TTL và các trường hợp chưa được bảo vệ; không bịa fault-injection results. Không cần bổ sung bảng.
- [x] Giữ phạm vi fail-closed đối với implemented predicates trên controller-visible state; local lock không bảo đảm external resource state không đổi giữa reservation, deployment và steering. Kiểm tra câu nào còn hàm ý ngăn được mọi unsafe execution rồi giới hạn chính xác. Không gọi cơ chế hiện có là distributed atomic transaction.
- [x] Sau khi đã bỏ bảng failure modes, bảo đảm Section 3.3 còn một đoạn ngắn ánh xạ từng constraint tới failure mode tương ứng: CPU allocatable capacity → scheduling/allocation failure hoặc resource contention; memory capacity → scheduling/allocation failure hoặc memory pressure/OOM tùy runtime; MSD → không thể xử lý SID list theo forwarding profile (rejection/drop tùy target). Phân biệt failure có thể xảy ra với failure đã quan sát trên BMv2. Không cần khôi phục bảng thứ chín.
- [x] Chốt câu trả lời R2.5: placement–routing pair chỉ hiện thực và kiểm chứng cho một VNF; routing anchor là profile được kiểm tra thêm, không phải waypoint bắt buộc; compiler dùng BFS theo P4 adjacency, exact-depth contract và kiểm tra materialized path profiles. Xác nhận không dùng cached compiled paths trong pipeline đánh giá. Eq. (8) chỉ là desired full-chain soundness condition, không phải bảo đảm đã chứng minh. Không bổ sung thuật toán multi-VNF mới; không tuyên bố đã giải quyết đầy đủ full-chain realization.

**Nghiệm thu:** Mọi safety claim có phạm vi và thời điểm kiểm tra cụ thể, phù hợp code và bằng chứng. Reviewer 5.4 nhận được giải thích trực tiếp về mask refresh (mỗi decision), state version, optional TTL và transient external changes; Reviewer 2.5 nhận được câu trả lời rõ ràng về anchor, cache và giới hạn multi-VNF.

## P1.1 — Bảo toàn bằng chứng định lượng sau khi bỏ Supplementary (Reviewers 2.3, 2.4, 5.5)

**Vị trí:** Sections 6.1, 6.3–6.4, 6.8, 6.10; Figures 3–4; Conclusion.

- [x] Từ đúng bộ kết quả hiện hành, giữ 1–2 câu định lượng về service latency và SLA pressure của HARP so với baseline mạnh, ưu tiên SAF-H và điều kiện workload đã báo cáo. Ghi metric, đơn vị, population (admitted requests nếu đúng log) và mẫu số SLA. Không nhầm service latency với decision latency hoặc deployment latency; không so sánh trực tiếp nếu admitted populations khác nhau mà không nói rõ. Nếu dữ liệu không đủ, thu hẹp claim về operational objectives thay vì tạo số liệu.
- [x] Section 6.1 công bố Holm families cho 21 combined-intensity contrasts và 15 fixed-profile arrival contrasts. Nếu kết quả đã có, tóm tắt số trường hợp có ý nghĩa theo hướng có lợi/bất lợi cho HARP ngay sau Figures 3–4; dùng đúng family, comparator và protocol. Nếu không sử dụng các kiểm định này trong bài, bỏ mô tả family tương ứng, không tuyên bố statistical superiority từ mean curves. Không cần bảng p-values mới.
- [x] Giữ phân biệt combined-intensity (thay arrival probability, và demand/depth/TTL trên 1.0) với fixed-profile arrival-rate sweep. Figure 3 có bốn policies, Figure 4 có năm policies; không tuyên bố CSPF đã được đánh giá trong Figure 3 nếu không có curve tương ứng.
- [x] Đồng bộ Conclusion: chỉ nêu HARP cải thiện acceptance trong các điều kiện cụ thể được chứng minh, không tuyên bố ưu thế phổ quát. Table 8(C) tại 100 background chains cho thấy HARP cao hơn SAF-H về mean ở cả ba topology, nhưng không phải luôn tốt hơn CSPF (NSFNET thấp hơn, GEANT2 bằng sau làm tròn). Giữ nguyên kết quả bất lợi cho HARP. Không thêm sensitivity experiments hoặc supplementary tables.

**Nghiệm thu:** Mỗi kết luận định lượng dùng để trả lời reviewer có bằng chứng ngay trong 8 bảng, 5 hình hoặc đoạn văn của manuscript. Không còn kiểm định được công bố nhưng không được sử dụng hoặc claim dựa riêng vào tài liệu ngoài bài.

## P1.2 — Khóa độ tin cậy của timing và phạm vi scalability/stability (Reviewers 4.2, 5.5)

**Vị trí:** Section 6.7, Tables 6–8, Figure 5, Sections 6.9–6.10.

- [x] Truy nguyên Table 8(A) từ 20 seed-level P95 records. Đặc biệt kiểm tra SAF-H tại 100 nodes: candidate-construction P95 = 405.154 ms và total decision P95 = 416.242 ms (so với 1.970 và 6.857 ms ở 50 nodes). Kiểm tra units, timer boundaries, aggregation, số seeds và đúng shared-host protocol. Giữ dữ liệu nếu log xác nhận; không sửa vì kết quả bất thường. Nếu đã có matched serialized records được xác minh cho cùng cấu hình, có thể dùng chúng thay thế đồng bộ cả Table 8(A), Figure 5 và text, không trộn protocol.
- [x] Nếu thiếu CPU/thread/concurrency metadata, giữ đúng giới hạn đã công bố: shared-host timings là observed performance, không phải isolated algorithmic latency; không kết luận HARP có complexity/scaling tốt hơn SAF-H từ điểm 100 nodes. Tách historical Vietnam serialized timing khỏi synthetic shared-host timing. Không cộng các component P95 để suy ra total P95.
- [x] Xác nhận crossed topology/occupancy matrix (25/50/100 nodes × 0/25/50/100 chains, 20 seeds, 1.000 decisions/seed) và các ranges đã đưa vào Section 6.9 bằng manifest/log. Phân biệt background occupancy mô phỏng với concurrent live service deployment; không suy rộng sang nhiều service types nếu dùng một fixed resource profile.
- [x] Với live admission-only sweep concurrency 1/2/4, chỉ 10 requests/mức: ghi rõ đây là phép đo thăm dò, P95 từ mẫu nhỏ, không đủ chứng minh tail latency dưới tải lớn. Giữ đúng phạm vi timer live (reservation, local lock, state mutation, durable checkpoint) khác simulator predicate-only. Không cần thêm một load-test campaign.
- [x] Kiểm tra log 18 exact-old vVOC replacement cycles và 4.952/4.952 request IDs ở Table 6; xác nhận counters loss/duplicate, lifecycle ordering, probe windows và MSD counter increments. Kết luận chỉ là zero observed loss trong các cửa sổ probe của campaign cụ thể. Không đồng nhất 12-hour API run hoặc 3-hour occupancy runs với continuous deployment; không tuyên bố stable-address flow continuity, ordered multi-VNF traversal, multi-service hoặc multi-day stability. Giữ giới hạn BMv2 software target.

**Nghiệm thu:** Các số liệu timing và migration được truy về đúng run; Table 8, Figure 5 và phần diễn giải không mâu thuẫn. Phản hồi R4.2/R5.5 trình bày rõ evidence đã có và những gì chưa được đo. Không bắt buộc chạy lại benchmark nếu log hiện có đủ và claims đã được giới hạn đúng.

## Điều kiện chốt bản nộp

- [x] Hoàn thành 5 nhóm trên; cập nhật duy nhất các đoạn/bảng/hình bị ảnh hưởng, không sửa lan rộng. Giữ 8 tables, 5 figures, 2 algorithms và không có tham chiếu Supplementary Tables trong manuscript hoặc response letter.
- [x] Đồng bộ Responses to Reviewers với bản cuối: giữ nguyên comment gốc, trả lời trực tiếp, trỏ đúng section/table/figure. Đặc biệt không lặp các kết quả, checkpoint, protocol hoặc cam kết full-chain của bản cũ. Với R2.5 và R5.5, thừa nhận phạm vi chưa kiểm chứng thay vì đánh dấu fully addressed một cách tuyệt đối.

**Dừng revision sau khi các điều kiện trên đạt.** Không yêu cầu thêm thí nghiệm ngoài các nhận xét phản biện, không yêu cầu sửa các điểm minor hay tối ưu bố cục. Việc hoàn thành checklist là tiêu chí nghiệm thu nội bộ, không phải bảo đảm quyết định chấp nhận của FGCS.
## Kết quả thực hiện 25/11/2026

Đã đối chiếu trên bản main thầy vừa cập nhật. Biên bản và đường dẫn script/raw records: [evidence/version2_20261125/AUDIT.md](evidence/version2_20261125/AUDIT.md).

- Table 3: kiểm toán đủ 18 contrasts bằng enumeration; sửa p-values/effects và giữ mean/CI đúng dữ liệu. Kết luận Holm vẫn 1/6/2 trước SAF-H và 8/0/1 trước CSPF. Hai ô CSPF được nêu có p_H = 3.05e-5 và 4.58e-5.
- Eq. (24): dùng implementation log-probabilities, phân biệt M/U/F và ratio=1 khi all-false mask; mã sb3-contrib 2.7.1 đã được đọc trực tiếp. Probe số học dùng PyTorch 2.4.1 của host, được ghi rõ trong hồ sơ, không giả là tái tạo môi trường train.
- Figure 1: chỉ đổi nhánh empty/invalid mask → guarded search → pair tới independent admission hoặc NO_SAFE_ACTION. Giữ các phần còn lại, Figure 2 và bố cục Table 3 một cột do thầy sửa.
- TTL/freshness: mô tả cơ chế và giới hạn vì không có fault-injection campaign đủ chứng cứ; không gán effective backend TTL cho mọi run.
- Main/response có kết quả chain opt-in, đúng attribution giữa framework và HARP; không thêm bảng/hình/supplement.
- Các ô trên là nghiệm thu source, số liệu và phạm vi claim. Compile/rà toàn bộ PDF và xuất bản clean/marked vẫn do tác giả làm trên Overleaf theo workflow đã chốt.
