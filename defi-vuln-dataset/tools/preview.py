"""Render an offline bilingual overview from aggregate counts only."""
import argparse

if __package__:
    from . import release as base
else:
    import release as base

OUT = base.ROOT / 'preview.html'


def render(s, r):
    sections = [
        ('Coverage', 'Phạm vi', [
            ('Provisional case groups', 'Nhóm case tạm thời', s['case_groups']),
            ('Distinct labeled file hashes', 'Hash file gắn nhãn khác nhau', s['source_hashes']),
            ('Original source packages', 'Gói source gốc', s['original_available']),
            ('IDs with Notion references', 'ID có liên kết Notion', s['notion_ids']),
            ('Labeled file compiles', 'ID compile đạt trên file gộp', s['compile_pass']),
            ('Buildable in at least one layout', 'ID build được ít nhất một dạng', r['any_layout_pass']),
        ]),
        ('Logic scope', 'Phạm vi logic', [
            ('Single contract', 'Một contract', s['scope']['single_contract']),
            ('Multiple contracts', 'Nhiều contract', s['scope']['multi_contract']),
            ('Unresolved', 'Chưa xác định', s['scope']['unresolved']),
        ]),
        ('Label sets', 'Các bộ nhãn', [
            ('Historical baseline', 'Baseline lịch sử', s['baseline']),
            ('Static review', 'Đã rà tĩnh', s['static_ready']),
            ('IDs with proposed positions', 'ID có vị trí đề xuất', s['statement_ids']),
            ('Category disagreements', 'ID bất đồng loại', s['category_conflicts']),
            ('Formally confirmed', 'Xác nhận chính thức', s['formally_confirmed']),
        ]),
        ('Position provenance', 'Nguồn vị trí', [
            ('Proposed positions', 'Tổng vị trí đề xuất', s['statement_positions']),
            ('Notion code mapping', 'Đối chiếu code Notion', s['origins']['notion_code_mapping']),
            ('Reviewer proposals', 'Reviewer đề xuất', s['origins']['static_review_proposal']),
            ('Context only (included)', 'Trong đó chỉ ghi ngữ cảnh', s['context_only']),
        ]),
        ('Packaging review', 'Rà soát đóng gói', [
            ('IDs queued for review', 'ID trong ba nhóm chờ rà', r['queue_ids']),
            ('Reassessed after compilation', 'ID xét lại sau compile', r['reassessed']),
            ('Still missing evidence among these', 'Trong đó còn thiếu bằng chứng',
             r['reassessed_with_remaining_gaps']),
            ('Original files packaged', 'File gốc đã đóng gói', r['packaged_files']),
            ('Files without SPDX marker', 'File thiếu dấu hiệu SPDX',
             r['packaged_files'] - r['spdx_marker_files']),
        ]),
    ]
    base.require(type(s['ids']) is int and s['formally_confirmed'] == 0, 'Update draft notice')
    blocks = []
    for title, vi, items in sections:
        cells = []
        for en, vn, n in items:
            base.require(type(n) is int and n >= 0, 'Only counts allowed')
            cells.append(f'<dt>{en}<small lang="vi">{vn}</small></dt><dd>{n}</dd>')
        blocks.append(f'<section><h2>{title}<small lang="vi">{vi}</small></h2>'
                      f'<dl>{"".join(cells)}</dl></section>')
    return ("""<!doctype html>
<html lang="en"><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>DeFi dataset · 0.1.0 draft</title>
<style>
*{box-sizing:border-box}body{margin:4vw auto;padding:0 4vw;max-width:1180px;
font:16px/1.5 system-ui,sans-serif;background:#f4f6f3;color:#122d36}
header{border-top:5px solid #007362;padding-top:1rem}h1{font-size:clamp(2rem,5vw,4rem);margin:0}
main{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,300px),1fr));gap:1rem}
section{background:white;border:1px solid #cedbd6;border-radius:12px;padding:1.2rem;break-inside:avoid}
h2{margin:0 0 .7rem;font-size:1.3rem}small{display:block;font-weight:400;color:#50656c;font-size:.9rem}
dl{display:grid;grid-template-columns:1fr auto;margin:0}dt,dd{border-top:1px solid #e3ebe7;padding:.55rem 0}
dd{margin:0;text-align:right;font:bold 1.4rem monospace;color:#006353}
strong{color:#924805}p{max-width:85ch}footer{margin:1.4rem 0}
</style>
<header>DeFi · Solidity &nbsp; / &nbsp; 0.1.0 draft · Bản nháp
<h1>""" + str(s['ids']) + """ sample IDs <small lang="vi">Số ID mẫu trong dataset</small></h1>
<p><strong>Provisional labels. No formal ground truth yet.</strong>
Label sets overlap. Unlabeled examples are unknown. Counts refer to IDs unless otherwise stated.</p>
<p lang="vi">Nhãn đang ở mức đề xuất. Chưa có GT chính thức. Các bộ nhãn giao nhau.
Mẫu thiếu nhãn có trạng thái chưa biết. Đơn vị mặc định là ID mẫu.</p></header>
<main>""" + '\n'.join(blocks) + """
<section><h2>Research limits<small lang="vi">Giới hạn sử dụng</small></h2>
<p>Use for descriptive analysis. Absolute recall is unsupported. Compilation is a recorded
build result and does not validate labels. Independent review and redistribution review are pending.</p>
<p lang="vi">Dùng để thống kê mô tả. Chưa đủ căn cứ công bố recall tuyệt đối.
Kết quả compile lấy từ báo cáo và không xác thực nhãn. Còn chờ duyệt độc lập
và rà quyền phân phối.</p></section></main>
<footer>Aggregate preview only · <span lang="vi">Bản xem trước chỉ chứa thống kê tổng hợp</span></footer>
</html>
""").encode()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--write', action='store_true')
    args = parser.parse_args()
    html = render(base.read(base.ROOT / 'metadata/summary.json'),
                  base.read(base.ROOT / 'metadata/review_summary.json'))
    if args.write:
        OUT.write_bytes(html)
    else:
        base.require(OUT.read_bytes() == html, 'Stale preview')


if __name__ == '__main__':
    main()
