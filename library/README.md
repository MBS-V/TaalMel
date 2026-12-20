# library/ - curated simpler moves (owner: Bhavagna)
Each `moves/*.json` follows `schemas/move.schema.json`: metadata (counts, difficulty 1-3, focus, has_turn, en/hi names and per-count coaching), a pose recording of the move, its beat times, entry/exit pose angles and **provenance**.

The library has 7 moves. Six are **synthetic, original stick-figure keyframes** (`tools/generate_synthetic_moves.py`), not human recordings. One, `anshu_open_arm_sway.json`, was cut from a consenting participant's recording with `tools/cut_move_from_pose.py`; its consent and licence are recorded in the file. To add another recorded move: find the counts with `tools/list_counts.py`, then cut them with `tools/cut_move_from_pose.py`. Never add copyrighted choreography or clips you don't have permission to use.
