# 공개 fastText 한국어 벡터(CC BY-SA 3.0)를 게임용 데이터로 바꿉니다.
# 실행: python build_data.py  (추가 설치 없음)
import array, gzip, io, json, math, re, urllib.request

URL = "https://dl.fbaipublicfiles.com/fasttext/vectors-crawl/cc.ko.300.vec.gz"
LIMIT = 150000  # 낱말 수
HANGUL = re.compile(r"^[가-힣]{1,8}$")
# 조사가 붙은 형태 걸러내기 (완벽하지는 않습니다)
JOSA = ("은", "는", "을", "를", "에서", "에게", "으로", "까지", "부터")

words, seen, data = [], set(), array.array("b")
with urllib.request.urlopen(URL) as res:
    lines = io.TextIOWrapper(gzip.GzipFile(fileobj=res), encoding="utf-8", errors="ignore")
    next(lines)  # 첫 줄은 크기 정보
    for line in lines:
        parts = line.rstrip().split(" ")
        w = parts[0]
        if len(parts) != 301 or not HANGUL.match(w) or w in seen:
            continue
        if any(w.endswith(j) and w[:-len(j)] in seen for j in JOSA):
            continue
        v = [float(x) for x in parts[1:]]
        n = math.sqrt(sum(x * x for x in v)) or 1
        top = max(abs(x) for x in v) / n or 1
        data.extend(round(x / n / top * 127) for x in v)
        words.append(w)
        seen.add(w)
        if len(words) % 1000 == 0:
            print(len(words), "개 처리")
        if len(words) == LIMIT:
            break

with open("words.json", "w", encoding="utf-8") as f:
    json.dump(words, f, ensure_ascii=False)
with open("vectors.bin", "wb") as f:
    data.tofile(f)
print("완료: words.json, vectors.bin")
