# QQQ 200일 이격도 차트 (charts 브랜치)
텔레그램 미국장 브리핑용 자동 업로드 브랜치입니다. main(GitHub Pages)과 분리되어 있어요.
- `data/qqq_hist.json` : QQQ 일봉 OHLC·200일선·120/200주선·공포매수 단계 (최근 600봉)
- `tools/export.pine` : TradingView에서 최근 봉 데이터를 뽑는 Pine 코드
- `tools/update.py new.json` : 새 봉 병합
- `tools/tvchart.py qqq/qqq_YYYYMMDD.png 320` : 차트 PNG + 텔레그램 캡션(.txt) 생성
- `qqq/` : 날짜별 차트, `latest.png`
