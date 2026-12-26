# MachiKania KM-BASIC エミュレータ

MachiKania の KM-BASIC プログラムを Windows / Linux 上でエミュレートして実行できるようにPythonで作成したインタプリタです。
PC上でMachiKania(KM-BASIC) のプログラミング・検証ができることを目的にしています。  

表示には pygame を使います 。  
実装している機能はKM-BASICの対応バージョン KM-1512(MachiKania Ver. 1.7) 以降の Type P/PU です。  
（実装している機能の詳細は「対応範囲」を参照）

<img width="450" height="330" alt="image" src="https://github.com/user-attachments/assets/e1b4f5e3-8155-4c4d-8eca-955a921221c2" />

## 事前準備  

kmbasic.py をこのリポジトリの Releases  
https://github.com/momoji-san/kmbasic-emu/releases  
からダウンロードしてください。  

**Linux (Ubuntu)**  

下記コマンドを実行してpygameをインストール
```
sudo apt install python3-pygame
```

**Windows**

python.org から Python をインストールし、コマンドプロンプトで下記コマンドを実行してpygameをインストール

```
py -m pip install pygame-ce
```

## KM-BASICの実行方法  

3DWAVE.BAS を実行する場合の例。  
BASICファイル名の .BAS は省略可能です。  

**Linux**  

```
python3 kmbasic.py 3DWAVE.BAS
```
**Windows**

```
py kmbasic.py 3DWAVE.BAS
```


**実行オプション:**

BASファイル名の後に下記を指定できます。

- `--scale x` : 表示サイズをx倍にする (既定値は3倍)
- `--frameskip x` : 表示をxフレームに1回に間引く (表示高速化用、既定値は1)
- `--mode PU` : Type PUモード (336x216、SYSTEM$(0)="Puerulus"、既定値)
- `--mode P` : Type Pモード (320x240、SYSTEM$(0)="Phyllosoma")

Windowsで3DWAVE.BASをType Pモードで実行し、画面サイズを2倍で表示する場合の例  
```
py kmbasic.py 3DWAVE --scale 2 --mode P
```

## キー操作

MACHIKAP.INIで下記を指定した状態になります。
```
EMULATEBUTTONUP=38
EMULATEBUTTONDOWN=40
EMULATEBUTTONLEFT=37
EMULATEBUTTONRIGHT=39
EMULATEBUTTONSTART=83
EMULATEBUTTONFIRE=70
```

- 矢印キー: 移動
- Fキー: Fire
- Sキー: Start
- その他のキーボードのキーは READKEY / INKEY / INPUT$ で読み取り可能

## 対応範囲

### 言語仕様・入出力関連

- 変数 (整数・実数・文字列。A / A# / A$ は実機と同じく同一変数)・配列・FOR/NEXT・IFブロック・GOTO/GOSUB・文字列・CDATA/PUTBMP
- グラフィック: GCLS, BOXFILL, LINE, CIRCLE, CIRCLEFILL, PUTBMP, GPRINT,GPALETTE, POINT,USEGRAPHIC、GCOLOR、PSET、GCOLOR()
- KEYS(), RND(), DEC$(), HEX$(), WAIT
- SOUND / MUSIC (ABC notation) / PLAYWAVE
- ファイル操作: SETDIR / GETDIR$ / FFIND$ / FINFO / FOPEN / FINPUT$ /FGET / FPUT / FGETC / FPUTC / FPRINT / FSEEK / FLEN / FREMOVE /FRENAME / MKDIR
   (カレントフォルダをMachiKaniaのルートとして扱い、長いファイル名は8.3形式の短縮名で表示)
- キーボード入力: READKEY / INKEY / INPUT$
- タイマー割り込み: USETIMER / INTERRUPT (TIMER, DRAWCOUNT, KEYS, INKEY,WAVE, CORETIMER) / INTERRUPT STOP / TIMER() / CORETIMER()
- RTC: STRFTIME$(), GETTIME$(), SETTIME (実機と同じくGMT)
- OPTION CLASSCODE (クラス定義を1つのBASファイルに収める)
- BASICで書かれたクラス (FIELD/METHOD/NEW/静的メソッド) の読み込み
- CKNJ8/CKNJ12/CKNJ16 (日本語表示) と HTTPD は組み込みクラスとして実装  
  また、CKNJ8/CKNJ12/CKNJ16のフォントはPCのOSのフォントを元に表示しているので、実機とは書体が異なります

### ネットワーク関連

PCのネットワーク接続をそのまま使うので、SSID/パスワード設定は不要です。
  
**クライアント系:**
- TCPCLIENT / TLSCLIENT / TCPSEND / TCPRECEIVE /TCPSTATUS / TCPCLOSE / DNS$() / IFCONFIG$() / WIFIERR() / NTP

**サーバー系:** 
- TCPSERVER / TCPACCEPT()、コネクションID付きのTCPSEND / TCPRECEIVE / TCPSTATUS / TCPCLOSE、HTTPDクラス(START / START$ / LASTURI$ / GETPARAM$)
PCがサーバーになるので、ブラウザからは http://localhost/ で開けます。  
環境によっては管理者権限での設定やファイアウォールの許可が必要です。

### 未対応機能

- 周辺機器I/O (GPIO IN/OUT/PWM/ANALOG、I2C、SPI、SERIAL系)、C埋め込み機能。

## クラスファイルについて

CKNJ8/CKNJ12/CKNJ16 (日本語表示) と HTTPD は組み込まれているため、LIBフォルダにクラスファイルが無くても動作します。  
その他のクラスを利用するときは、実機同様LIBフォルダまたはカレントフォルダにクラスファイルを配置してください。

## ライセンス

このリポジトリで公開している kmbasic.py はMITライセンスですが、KM-BASICの仕様はKM-BASICのライセンス（LGPL v2.1）に帰属します。

## 参考

ケンケンのホームページ  
&emsp;MachiKania Type P  http://www.ze.em-net.ne.jp/~kenken/machikania/typep.html  
&emsp;MachiKania Type PU  http://www.ze.em-net.ne.jp/~kenken/machikania/typepu.html  
MachiKania GitHub  
&emsp;https://github.com/machikania/phyllosoma

## 更新履歴

2026/12/20 Ver.1.0  ＜KM-1512(MachiKania Ver. 1.7) 対応版＞ 公開

