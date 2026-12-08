# CVNSS4.0 — Shared Technology Library v1.1.0

> Đóng băng cấu trúc ngôn ngữ, không đóng băng năng lực học của AI.

Danh mục 49 repository được chọn theo khả năng tái sử dụng. Không phải monorepo, package manager hoặc chứng nhận tương thích. 27 README được rà soát trong các lượt kiểm tra kiến trúc; các mục còn lại mới xác nhận tồn tại và đề xuất vai trò.

- [Registry JSON](../specs/shared-library.v1.json)
- [Unified contract](../specs/unified-ecosystem.v1.json)
- [Frozen ABI](STRUCTURED-ABI.md)
- [Verifier](../scripts/verify_shared_library.py)

## Nền tảng bất biến và toán học

| Dự án | Lĩnh vực | Điểm kết nối | Trạng thái |
|---|---|---|---|
| [CVNSS4.0](https://github.com/xulytiengviet/CVNSS4.0) | DNA ngôn ngữ | CQN ↔ CVN/CVSS; candidates | audit-safe oracle |
| [B27](https://github.com/xulytiengviet/B27) | Codec / Base27 | UTF-8 / ký hiệu ↔ digit/trit | codec reference |
| [trit-engine](https://github.com/xulytiengviet/trit-engine) | Toán học tính toán | digit/trit → kernel | research backend |
| [TinyKk](https://github.com/xulytiengviet/TinyKk) | Trí tuệ cấu trúc | CQN → 4 feature IDs | frozen ABI 2 |
| [Tinytrit](https://github.com/xulytiengviet/Tinytrit) | Tính toán tam phân / VSA | trit → VSA / BitNet kernels | Trinity upstream reference; adapter not verified |
| [tritnet](https://github.com/xulytiengviet/tritnet) | Ternary neural research | trits → tensor computation | catalog candidate |
| [ternary-eco](https://github.com/xulytiengviet/ternary-eco) | Ternary ecosystem | trit tooling → reusable primitives | catalog candidate |
| [trit](https://github.com/xulytiengviet/trit) | Tam phân | trit primitives → adapters | catalog candidate |
| [3trit](https://github.com/xulytiengviet/3trit) | Tam phân | ternary representation → adapters | catalog candidate |

## Xử lý ngôn ngữ

| Dự án | Lĩnh vực | Điểm kết nối | Trạng thái |
|---|---|---|---|
| [Tokenizer](https://github.com/xulytiengviet/Tokenizer) | NLP / signal IR | syllable → token / phoneme IR | separate token ABI |
| [TriNet](https://github.com/xulytiengviet/TriNet) | Biểu diễn âm tiết | text → spans / candidate graph | existing candidate graph |
| [chukhongdau](https://github.com/xulytiengviet/chukhongdau) | Khôi phục dấu | undotted text → candidate CQN | catalog candidate |
| [chuviettat](https://github.com/xulytiengviet/chuviettat) | Từ điển viết tắt | abbreviations → expansion candidates | catalog candidate |
| [underthesea](https://github.com/xulytiengviet/underthesea) | NLP baseline | CQN → segmentation / annotations | upstream reference; catalog candidate |

## Dữ liệu

| Dự án | Lĩnh vực | Điểm kết nối | Trạng thái |
|---|---|---|---|
| [Vcorplus](https://github.com/xulytiengviet/Vcorplus) | Ngữ liệu học | licensed corpus → train/dev/test | pinned corpus v1 |
| [com](https://github.com/xulytiengviet/com) | Lõi dữ liệu Cơm / Vcorn | licensed data → lexicon / features | existing pinned federation adapter; CI unconfirmed |
| [Database](https://github.com/xulytiengviet/Database) | Data foundation / speech GOLD | provenance → dataset manifests | research preview |

## Mô hình và huấn luyện

| Dự án | Lĩnh vực | Điểm kết nối | Trạng thái |
|---|---|---|---|
| [vinano](https://github.com/xulytiengviet/vinano) | Huấn luyện / chưng cất | feature rows → model sinh | existing TinyKk adapter |
| [Student](https://github.com/xulytiengviet/Student) | TinyLLM | tokens → neural scores | legacy pinned baseline |
| [GPT_CVNSS4.0](https://github.com/xulytiengviet/GPT_CVNSS4.0) | Teacher / LLM | text → teacher responses | catalog candidate; rights and quality gate |
| [TinyLLM_Vietnamese](https://github.com/xulytiengviet/TinyLLM_Vietnamese) | TinyLLM | corpus → small models | catalog candidate |
| [VAI](https://github.com/xulytiengviet/VAI) | Phương pháp huấn luyện | research recipe → experiments | pinned reference |

## Suy luận

| Dự án | Lĩnh vực | Điểm kết nối | Trạng thái |
|---|---|---|---|
| [kifa](https://github.com/xulytiengviet/kifa) | Suy luận chuỗi | candidate lattice → ranked paths | existing lattice integration |

## Ngữ âm và tiếng nói

| Dự án | Lĩnh vực | Điểm kết nối | Trạng thái |
|---|---|---|---|
| [bila-g2p](https://github.com/xulytiengviet/bila-g2p) | Ngữ âm học | CQN/CVSS → phoneme candidates | middleware; SEA-G2P backend required |
| [B27-G2P](https://github.com/xulytiengviet/B27-G2P) | Ngữ âm học native | CVSS syllable → phoneme | offline SDK; unknown explicit |
| [Bila-TTS](https://github.com/xulytiengviet/Bila-TTS) | Tổng hợp tiếng nói | phoneme / text → audio | speech adapter candidate |

## Compiler, IR và HDL

| Dự án | Lĩnh vực | Điểm kết nối | Trạng thái |
|---|---|---|---|
| [kokakola](https://github.com/xulytiengviet/kokakola) | Compiler native | CVNSS syntax → Koka typed core | KK v0.2 reference |
| [bilascript](https://github.com/xulytiengviet/bilascript) | Ngôn ngữ lập trình | CVNSS keywords → AST → JS | v4 frontend; separate keyword IDs |
| [nhdl](https://github.com/xulytiengviet/nhdl) | Mô tả phần cứng | BilaScript subset → VHDL-2008 | GHDL reference; hardware unverified |
| [CVNSS4.0-CIR](https://github.com/xulytiengviet/CVNSS4.0-CIR) | Biểu diễn trung gian | UTF-8 / trit → typed IR | research reference |
| [CIRhub](https://github.com/xulytiengviet/CIRhub) | Hạ tầng thực thi | IR / provenance → verified trace | research reference |
| [Bila-llvm](https://github.com/xulytiengviet/Bila-llvm) | Compiler backend | typed IR → native code | catalog candidate |

## Edge AI

| Dự án | Lĩnh vực | Điểm kết nối | Trạng thái |
|---|---|---|---|
| [vLLM-ESP32-S3](https://github.com/xulytiengviet/vLLM-ESP32-S3) | Microcontroller LLM | exported tokens/weights → MCU inference | device reference; separate model ABI |
| [homeai](https://github.com/xulytiengviet/homeai) | AI gia dụng | Vietnamese commands → local intent | catalog candidate |
| [vi.llm.asm](https://github.com/xulytiengviet/vi.llm.asm) | Bare-metal LLM | token → assembly inference | catalog candidate |
| [VieNeu-TTS-Lite-ESP32-S3](https://github.com/xulytiengviet/VieNeu-TTS-Lite-ESP32-S3) | Embedded speech | text/phonemes → audio | catalog candidate |

## Tín hiệu

| Dự án | Lĩnh vực | Điểm kết nối | Trạng thái |
|---|---|---|---|
| [Biotrit](https://github.com/xulytiengviet/Biotrit) | Tín hiệu sinh học | DSP → trit → linguistic candidates | research preview |
| [speech2action](https://github.com/xulytiengviet/speech2action) | Speech / action | speech intent → action representation | catalog candidate |
| [morsetrit](https://github.com/xulytiengviet/morsetrit) | Truyền tín hiệu | symbol → ternary channel | catalog candidate |
| [Rhythm](https://github.com/xulytiengviet/Rhythm) | Tín hiệu / nhịp | sequence → signal features | catalog candidate |

## Tin cậy và mật mã

| Dự án | Lĩnh vực | Điểm kết nối | Trạng thái |
|---|---|---|---|
| [B27-PQC-128](https://github.com/xulytiengviet/B27-PQC-128) | Mật mã hậu lượng tử | exact bytes → signed transcript | experimental; no independent audit |

## Ứng dụng

| Dự án | Lĩnh vực | Điểm kết nối | Trạng thái |
|---|---|---|---|
| [BilaKey_PC](https://github.com/xulytiengviet/BilaKey_PC) | Bộ gõ Windows | input sequence → CQN | IME adapter candidate |
| [Bilakey](https://github.com/xulytiengviet/Bilakey) | Bộ gõ | input → CQN | catalog candidate; README not audited |
| [vinkey](https://github.com/xulytiengviet/vinkey) | Bộ gõ cá nhân hóa | input + lexicon → candidates | personalized overlay candidate |
| [llmpdf](https://github.com/xulytiengviet/llmpdf) | Document AI | document text → grounded answers | catalog candidate |
| [ViOCR](https://github.com/xulytiengviet/ViOCR) | OCR | document image → Unicode text | catalog candidate |
| [Semantic-to-Skill-Compiler-S2SC-](https://github.com/xulytiengviet/Semantic-to-Skill-Compiler-S2SC-) | Robotics / skill compiler | intent → typed skill | catalog candidate |
| [freecode](https://github.com/xulytiengviet/freecode) | LLM gateway | authorized model API → normalized responses | catalog candidate |

| [vicore](https://github.com/xulytiengviet/vicore) | SDK / dịch vụ liên thông | CQN/CVN/CVSS → envelope, candidates, frozen feature ABI | SDK preview; CI pending |

## Quy tắc tái sử dụng

1. Tìm trong registry trước khi viết lại. Chọn một chủ sở hữu cho mỗi contract.
2. Pin commit, SHA-256 và giấy phép trước khi tích hợp runtime; không tự tải/chạy mã từ danh mục.
3. Giữ nguyên CQN, offsets Unicode codepoint, ứng viên nhập nhằng, provenance. Feature ABI 2 không đồng nhất token/phoneme/syntax/model/wire/native ABI.
4. Kiểm thử golden vectors, negative tests, round-trip có metadata và parity backend; không tuyên bố khả nghịch nếu thiếu metadata.
5. Trọng số, corpus, thuật toán học, runtime có thể tiến hóa; thay đổi định danh ngôn ngữ bắt buộc ABI mới.
6. Không phát hành dữ liệu, converter hoặc weights thiếu quyền; giữ upstream notices. Không gắn nhãn GOLD khi chưa thẩm định.

## Kiểm tra

`python scripts/verify_shared_library.py` — kiểm tra metadata và hợp đồng cục bộ; không chạy mã của 49 repository. Tệp converter người dùng không được đăng lại. Tùy chọn đối chiếu byte: `python scripts/verify_shared_library.py --converter /path/to/converter.js`.
