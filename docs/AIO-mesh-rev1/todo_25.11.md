# TODO — Hoàn thiện lần cuối AIO-Mesh.rev1n(4)

**Manuscript:** FGCS-D-26-03249. **Nguồn chuẩn theo checklist:** `AIO-Mesh.rev1n(4).pdf` (21 trang). Chỉ sửa các điểm dưới đây; giữ nguyên title, số liệu chưa có bằng chứng, reviewer comments; sửa mới dùng `\newrev{...}`. Mỗi đoạn LaTeX một dòng. SD hiển thị superscript.

## Trạng thái rà soát 25.11

Đã đồng bộ phần văn bản, asset Figure 1–2 và response có thể kiểm chứng. Theo quyết định biên tập mới nhất, bản nộp giữ đúng 8 bảng chính theo mapping đã chốt; không nộp bảng supplementary. Các mục phụ thuộc hồ sơ tác giả hoặc PDF build trên Overleaf vẫn mở.

## P0 — Bắt buộc trước khi chốt bản nộp

### P0.1 — Figures 1–2 và Abstract attribution (R2.1, R2.2, R2.5, R5.4)

- [x] Figure 1: policy mask đặt trước HARP action selection; candidate đi tới runtime admission độc lập; `NO_SAFE_ACTION` là nhánh mask rỗng; adaptive reward được đổi thành action-switching và đưa khỏi đường inference. Không thêm nhánh heuristic theo quyết định của tác giả.
- [x] Figure 2: policy mask trước HARP; selected pair tới independent runtime validation/reservation; 409 rejection không actuation.
- [x] Abstract: HARP là replaceable proposal policy; independent admission và migration thuộc runtime. Claim hardware-safety được giới hạn vào implemented predicates trên controller-visible state; không hàm ý full-chain guarantee.
- [x] Đối chiếu captions Figure 1–2 và response với Sections 4.1–4.6, 5.3–5.6, Algorithms 1–2, Eqs. (19)–(24), gồm admitted/rejected branches và SID-list payload guard trước actuation. Kiểm tra LaTeX input/path và `git diff --check` đạt; Overleaf PDF render vẫn chờ.

### P0.2 — Timing/scalability (R2.3, R2.5, R4.2, R5.5)

- [x] Table 8/Figure 5 dùng cùng 20-seed shared-host concurrent records. Giá trị bất thường SAF-H ở 100 nodes được giữ nguyên; không gọi là lỗi cộng P95.
- [x] Source/log xác nhận ms, timer boundary, 25/50/100-node topology, edge counts, implementation, 20 seeds và trace hashes. Manifest thiếu CPU model, thread count và concurrency theo job; bản thảo ghi rõ các run concurrent trên shared host và không quy mức tăng SAF-H 100-node cho scheduling hay nguyên nhân cụ thể nào.
- [x] Không có matched serialized HARP–SAF-H raw study đủ điều kiện. Giữ Table 8/Figure 5 là concurrent; không suy isolated algorithmic latency advantage.
- [x] Table 8 gộp ba panel theo mapping: timing topology-size, admission predicate theo named-substrate occupancy, và acceptance chọn lọc tại 100 chains; các panel là ba protocol riêng. Số liệu crossed simulator 25/50/100 nodes × 0/25/50/100 chains được giữ trong prose với giới hạn fixed-profile, không phải live Kubernetes concurrency.
- [x] Sửa câu complexity: Table 8 Panel A có candidate/selection/admission; Figure 5 chỉ plot candidate và total decision P95.
- [x] Phân biệt timer simulator (predicate checks, dừng trước state mutation) với timer live (reservation call gồm lock, state mutation, durable checkpoint). Đã nêu software versions còn trong manifest và metadata host còn thiếu.
- [x] Bỏ claim chung “at greater decision cost”; giữ timing comparison theo đúng protocol/cell. API RTT P95 169.95 ms và submission-to-steering P95 31.6 s còn trong manuscript.

### P0.3 — Freshness, empty-mask PPO và safety scope (R2.2, R2.4, R5.4)

- [x] Section 4.3 mô tả local snapshot-version/lock, `CORE_ROUTER_TELEMETRY_TTL_S` tùy chọn (không có default TTL), telemetry chưa ingest và thay đổi lúc deployment/steering nằm ngoài kiểm tra. Không có fault-injection log đủ để khôi phục claim thử nghiệm stale telemetry.
- [x] Mô tả `-1e8` float32 all-false uniform fallback và likelihood ratio với cùng mask ở rollout/update; ghi version train sb3-contrib 2.7.1.
- [x] Section 6.6/Table 5: 0 rejection trong các pre-step nonempty-mask states trên 180,000 offered decisions. Full 41.642% proposed hard-invalid union là metric khác, có thể chứa empty-mask fallback; không suy tỷ lệ từ marginal summaries.
- [x] `NO_SAFE_ACTION` chỉ có nghĩa các proposal/fallback đã thử đều không qua predicate, không chứng minh global infeasibility. Path/SID compile và admission trước actuation; controller payload được so với admitted SID list trước REST actuation. Không claim distributed transaction.

## P1 — Bằng chứng reviewer

### P1.1 — HIL repeated lifecycle (R5.5)

- [x] Section 6.7/Table 6 và raw trace: 18/18 replacements, 4,952/4,952 request IDs, zero duplicate/loss, max 339.8 ms giữa hai successful response liên tiếp trong một cycle, zero MSD-counter increment.
- [x] Sửa phạm vi: mỗi cycle có cửa sổ sequential HTTP `/echo` probe, recorded mean send interval 0.233–0.236 s (sleep 0.2 s cộng thời gian response), ít nhất hai response baseline trước submission, tiếp diễn đến 10 s sau xóa old Deployment. Client đổi /32 SRv6 route từ old Pod IP sang Ready new Pod IP sau steering confirmation; đây không phải stable service address hay một TCP flow duy trì suốt 3 giờ. Định nghĩa exact-old, request-ID denominator và max-gap window đã được đưa trực tiếp vào Section 6.7.
- [x] Phân biệt campaign 57 migrations (không đo continuous-flow preservation) với campaign 18 cycles trong Table 6. Không tuyên bố zero downtime, arbitrary traffic continuity, multi-service hay multi-day.
- [x] Table 6 accounting giữ theo request logs; `no feasible resilience pair` được giới hạn ở bounded candidate search, không phải global infeasibility. Table 8 không bị nhầm thành bảng 18 lifecycle cycles.

### P1.2 — Pair-to-chain và R2.5

- [x] Section 4.5: ingress-to-placement BFS, route-anchor profile check, exact-depth contract, không cache trong pipeline này. Eq. (8) là desired full-chain soundness implication chưa được chứng minh; HARP evidence pair/single-VNF; chain opt-in có bằng chứng thực thi hai relay Pods nhưng không chứng minh implication từ pair admission tới full chain.
- [x] Response nêu Hybrid thresholds 0.45/0.35, alert override, và không đánh giá riêng Hybrid transitions/superiority.

## Quyết định biên tập: gói nộp 8 bảng

- [x] Table 1: Positioning of AIO-Mesh against Representative Related Work (promoted from S1).
- [x] Table 2: Safe Acceptance across Topologies and Stress Workloads (existing Table 2).
- [x] Table 3: Statistical Comparison against Feasibility-Aware Heuristics (Table 3 + S3).
- [x] Table 4: Ablation Study of HARP (existing Table 4).
- [x] Table 5: Candidate Infeasibility and Runtime Safety Enforcement (Table 5 + S5 + S12).
- [x] Table 6: End-to-End and Long-Running Testbed Validation (Tables 6 + 8 + S28).
- [x] Table 7: Controlled MSD Fault-Injection Results (existing Table 7).
- [x] Table 8: Decision Latency, Validation Overhead, and Scalability (Tables 9 + 10 + selected S9).
- [x] Response và bản thảo không còn yêu cầu bảng supplementary; `supplement.tex` chỉ là nguồn lưu trữ nội bộ.

### Bổ sung prose sau khi bỏ supplementary

- [x] Section 3.3: mapping CPU/RAM/MSD → operational failure modes bằng prose; response R5.2 bỏ trỏ nhầm Table 1.
- [x] Section 6.4: số liệu audit giải thích Greedy/DAI có acceptance trùng nhau nhưng placement–route actions khác nhau.
- [x] Section 6.6: định nghĩa TTL-resolved và kết quả post-expiry-mask intervention kèm giới hạn; khớp response.
- [x] Section 6.7: giữ đầy đủ rejection accounting 12 h và E2E; định nghĩa exact-old, probe interval, request-ID denominator, response-gap window và route switch.
- [x] Section 6.8: bổ sung effect sizes/95% CIs/Holm tests tại intensity 1.2 và sign reversal của arrival sweep; không thêm bảng.
- [x] Section 6.9: synthetic acceptance cho 25/50/100 nodes, gồm đối chiếu SAF-H và các trường hợp không có ưu thế/ceiling; tách ý nghĩa khỏi shared-host timing.
- [x] Response sửa câu dẫn bảng đã bỏ, Table 1/failure mapping và cách diễn đạt lifecycle continuity; không sửa 20 reviewer comment blocks.
- [x] Giữ nguyên section/subsection order, toàn bộ 8 bảng, 5 figures, equations/algorithms, front matter, Introduction/contributions và các declarations so với snapshot trước lần bổ sung prose này.

- [x] Section 6.7: thêm bằng chứng chain opt-in `orchchain20261124c` (hai relay Pods, ba chặng SRv6/P4, 3/3 pilot + 20/20 follow-up, hash/counters khớp, zero MSD increment). Main/response phân biệt configured-chain execution với full-chain HARP selection/admission; UDP handoff và relay-processing scope được nêu rõ. Giữ nguyên 8 bảng và cấu trúc bài.

## P2 — Khóa hồ sơ nộp

- [x] Scripts/manifests ghi means/sample SD, seed-level timing P95, exact signed-rank zero/tie handling, Holm families 9 HARP–SAF-H / 9 HARP–CSPF / 15 arrival / 21 intensity, và 20,000 bootstrap resamples. Table 3 được kiểm toán và sửa p-values/effects theo checklist version 2; xem `evidence/version2_20261125/AUDIT.md`.
- [ ] **Một phần:** Bảng S1–S30 không thuộc gói nộp; nguồn LaTeX supplementary được lưu trữ nội bộ để truy nguyên, không được include/submit. Data and Code Availability chưa pin immutable revision ID của đúng source/evidence snapshot; funding code vẫn cần đối chiếu hồ sơ tác giả.
- [x] R4.1: bổ sung abbreviation lần đầu trong Abstract/main gồm AIOps, SRv6, VNF, P4, PPO, BMv2, NFVI, TTL, RTT, GAT, API, DAI, SAF-H, CSPF.
- [x] Bảng 8 dùng các giá trị timing/acceptance đã chọn; PDF render và khả năng đọc bảng gộp vẫn cần kiểm tra sau build.
- [x] Response đã đồng bộ với đúng 8 bảng chính, không còn trỏ tới bảng supplementary; timing, HIL scope, full-chain, package version và Figures 1–2 được giữ; reviewer comments được giữ.
- [ ] Sau Overleaf build, chốt references/page numbers của figures, tables và sections trong response.
- [ ] **Overleaf chờ tác giả:** compile PDF cuối với bibliography/assets, rà Figures 1–2, Figure 5, cross-references, revision marks, render các bảng gộp và clean/revision-marked exports. Không compile cục bộ theo workflow hiện tại.

## Việc còn mở

1. **Overleaf (tác giả):** compile PDF cuối; rà Figure 1–2, Figure 5, cross-references, revision marks, các bảng gộp và clean/revision-marked exports. Sau build, chốt page/figure/table references trong response.
2. **Hồ sơ nộp (tác giả/mentor):** pin immutable code/evidence revision trong Data and Code Availability và xác minh funding code theo hồ sơ tác giả.

## Điều kiện chốt bản nộp

Không xác nhận đã đáp ứng thuộc tính chưa đo. Các giới hạn còn công bố: full-chain HARP selection/admission và production VNF processing, live admission scaling theo topology/heterogeneous services, ASIC behavior, stable-address/general zero downtime và multi-day operation. Train-time package version của corrected checkpoints đã được ghi là sb3-contrib 2.7.1.
