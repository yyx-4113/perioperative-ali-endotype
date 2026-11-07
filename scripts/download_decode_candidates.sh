#!/usr/bin/env bash
# Auto-generated deCODE candidate downloader (15 files, hg38 per-protein GWAS)
# Usage: bash scripts/download_decode_candidates.sh <decode_token>
set -u
TOKEN="${1:-}"
if [ -z "$TOKEN" ]; then echo "usage: $0 <decode_token>"; exit 2; fi
DEST="data/pqtl/deCODE"
mkdir -p "$DEST"
LOG="$DEST/download.log"
echo "start $(date)" >> "$LOG"

declare -A SIZES
SIZES[11212_7_TXNDC5_TXND5.txt.gz]=954005300
SIZES[9275_2_CTSL_Cathepsin_L.txt.gz]=951295081
SIZES[5028_59_CD163_sCD163.txt.gz]=953163233
SIZES[2773_50_IL10_IL_10.txt.gz]=954009685
SIZES[2578_67_CCL2_MCP_1.txt.gz]=953705955
SIZES[4673_13_IL6_IL_6.txt.gz]=954507527
SIZES[3447_64_CXCL8_IL_8.txt.gz]=953463222
SIZES[2579_17_MMP9_MMP_9.txt.gz]=954332856
SIZES[3835_11_TLR2_TLR2.txt.gz]=953215610
SIZES[17398_55_HMOX1_HO_1.txt.gz]=953371315
SIZES[3037_62_IL1B_IL_1b.txt.gz]=953319460
SIZES[9117_4_IL36G_IL_1F9.txt.gz]=952912533
SIZES[16892_23_ENPP2_ENPP2.txt.gz]=954940060
SIZES[17694_32_PSME2_PSME2.txt.gz]=953144086
SIZES[4960_72_ANXA1_annexin_I.txt.gz]=954953014

for k in 11212_7_TXNDC5_TXND5.txt.gz 9275_2_CTSL_Cathepsin_L.txt.gz 5028_59_CD163_sCD163.txt.gz 2773_50_IL10_IL_10.txt.gz 2578_67_CCL2_MCP_1.txt.gz 4673_13_IL6_IL_6.txt.gz 3447_64_CXCL8_IL_8.txt.gz 2579_17_MMP9_MMP_9.txt.gz 3835_11_TLR2_TLR2.txt.gz 17398_55_HMOX1_HO_1.txt.gz 3037_62_IL1B_IL_1b.txt.gz 9117_4_IL36G_IL_1F9.txt.gz 16892_23_ENPP2_ENPP2.txt.gz 17694_32_PSME2_PSME2.txt.gz 4960_72_ANXA1_annexin_I.txt.gz
do
  expected=${SIZES[$k]}
  out="$DEST/$k"
  if [ -s "$out" ]; then cur=$(stat -c%s "$out" 2>/dev/null || echo 0); else cur=0; fi
  if [ "$cur" = "$expected" ]; then echo "SKIP (complete) $k" | tee -a "$LOG"; continue; fi
  echo "GET $k (have $cur / $expected) $(date)" | tee -a "$LOG"
  curl -s -C - --retry 6 --retry-delay 5 --retry-all-errors -o "$out" "https://download.decode.is/s3/download?token=$TOKEN&file=$k" -w "  http=%{http_code} got=%{size_download} time=%{time_total}s\n" >> "$LOG" 2>&1
  after=$(stat -c%s "$out" 2>/dev/null || echo 0)
  if [ "$after" = "$expected" ]; then echo "  OK $k" | tee -a "$LOG"; else echo "  INCOMPLETE $k ($after/$expected)" | tee -a "$LOG"; fi
done
echo "done $(date)" >> "$LOG"
