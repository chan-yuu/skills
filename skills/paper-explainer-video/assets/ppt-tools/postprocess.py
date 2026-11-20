"""pptxgenjs 输出的后处理：① 每页形状 id 唯一（pptxgenjs 会给视频和文本框重复 id）；② 视频“进入页面自动播放”。

    python tools/postprocess.py deck.pptx
"""
import re
import shutil
import sys
import zipfile

TIMING = ('<p:timing><p:tnLst><p:par><p:cTn id="1" dur="indefinite" restart="never" nodeType="tmRoot"><p:childTnLst>'
          '<p:par><p:cTn id="2" fill="hold"><p:stCondLst><p:cond delay="indefinite"/><p:cond evt="onBegin" delay="0">'
          '<p:tn val="2"/></p:cond></p:stCondLst><p:childTnLst><p:par><p:cTn id="3" fill="hold"><p:stCondLst>'
          '<p:cond delay="0"/></p:stCondLst><p:childTnLst><p:par><p:cTn id="4" presetID="1" presetClass="mediacall" '
          'presetSubtype="0" fill="hold" nodeType="afterEffect"><p:stCondLst><p:cond delay="0"/></p:stCondLst>'
          '<p:childTnLst><p:cmd type="call" cmd="playFrom(0.0)"><p:cBhvr><p:cTn id="5" dur="{dur}" fill="hold"/>'
          '<p:tgtEl><p:spTgt spid="{spid}"/></p:tgtEl></p:cBhvr></p:cmd></p:childTnLst></p:cTn></p:par></p:childTnLst>'
          '</p:cTn></p:par></p:childTnLst></p:cTn></p:par><p:video><p:cMediaNode vol="80000"><p:cTn id="6" fill="hold" '
          'display="0"><p:stCondLst><p:cond delay="indefinite"/></p:stCondLst></p:cTn><p:tgtEl><p:spTgt spid="{spid}"/>'
          '</p:tgtEl></p:cMediaNode></p:video></p:childTnLst></p:cTn></p:par></p:tnLst></p:timing>')


def fix_slide(xml, durs):
    k = [1]

    def renum(m):
        k[0] += 1
        return f'<p:cNvPr id="{k[0]}"'
    xml = re.sub(r'<p:cNvPr id="\d+"', renum, xml)
    m = re.search(r'<p:pic>\s*<p:nvPicPr><p:cNvPr id="(\d+)" name="([^"]*)"', xml)
    if m and '<a:videoFile' in xml and '<p:timing>' not in xml:
        dur = durs.get(m.group(2), 60000)
        xml = xml.replace('</p:clrMapOvr>', '</p:clrMapOvr>' + TIMING.format(spid=m.group(1), dur=dur), 1)
    return xml


def main(path):
    tmp = path + '.tmp'
    zin = zipfile.ZipFile(path)
    zout = zipfile.ZipFile(tmp, 'w', zipfile.ZIP_DEFLATED)
    n = 0
    for it in zin.infolist():
        if it.filename.endswith('/'):
            continue
        data = zin.read(it.filename)
        if re.match(r'ppt/slides/slide\d+\.xml$', it.filename):
            x = data.decode('utf-8')
            y = fix_slide(x, {})
            n += '<p:timing>' in y and '<p:timing>' not in x
            data = y.encode('utf-8')
        ct = zipfile.ZIP_STORED if it.filename.endswith(('.mp4', '.png', '.jpg')) else zipfile.ZIP_DEFLATED
        zout.writestr(it, data, compress_type=ct)
    zout.close()
    shutil.move(tmp, path)
    print(f'autoplay added to {n} slides')


if __name__ == '__main__':
    main(sys.argv[1])
