# Mapa rejestrów Modbus — Carel (`0000fe21aw12138080002004086nkvyz`)

Oficjalna definicja rejestrów sterownika **Carel** (używanego m.in. w pompie **Sunex Nexus Split EVI 14**) pobrana z aplikacji **Heat Pump Pro v1.8.9** (`com.sprsun.commonovs`).

## 1. Metadane i podsumowanie

- **Surowy plik JSON:** [`docs/carel_registers_raw.json`](carel_registers_raw.json)
- **Źródło upstream:** `https://m2m.sprsun.com/pk_json/0000fe21aw12138080002004086nkvyz/0000fe21aw12138080002004086nkvyz.json`
- **`product_key` (`pk`):** `0000fe21aw12138080002004086nkvyz`
- **Wersja definicji:** `v_20261126`
- **Metoda parsowania (`parse_method`):** `CLOUD-MODBUS-REPORT`
- **Łączna liczba parametrów:** **813** (obecnie zmapowanych w `ha-sunex-nexus`: **76**)

### Zakresy funkcji Modbus

| Funkcja Modbus | Liczba parametrów | Zakres adresów (dec) | Zmapowane w projekcie |
| :--- | :---: | :---: | :---: |
| FC 1 (Coil) | 82 | `0..109` | 2 |
| FC 2 (Discrete Input) | 209 | `0..239` | 4 |
| FC 3 (Holding) | 522 | `0..597` | 70 |

### Podział na zakładki aplikacji (`page_info`)

Zwykłe konto użytkownika (`0044`) widzi w aplikacji mobilnej jedynie zakładki **1, 6, 7, 10** (`accessIndexArr=[0,5,6,9]`), a konto serwisanta (`0088`/`01CC`) dodatkowo **2, 3, 4, 5, 11** (`accessIndexArr_cc=[0,1,2,3,4,5,6,9,10]`). Lokalnie przez `sprsun-proxy` dostępne są wszystkie rejestry.

| Strona | Zakładka | Widoczność w aplikacji | Parametrów | Zmapowane | Brakujące |
| :---: | :--- | :--- | :---: | :---: | :---: |
| 1 | [Parametry użytkownika (`User Mask`)](#strona-1) | Użytkownik + Serwis | 36 | 18 | 18 |
| 2 | [Odszranianie (`Defrost`)](#strona-2) | Serwis (`0088`/`01CC`) | 40 | 0 | 40 |
| 3 | [Pozostałe parametry / instalator (`Other Parm`)](#strona-3) | Serwis (`0088`/`01CC`) | 156 | 5 | 151 |
| 4 | [Ustawienia fabryczne / EEV (`User Mode`)](#strona-4) | Serwis (`0088`/`01CC`) | 90 | 0 | 90 |
| 5 | [Tryb ręczny (`Manual Control`)](#strona-5) | Serwis (`0088`/`01CC`) | 24 | 0 | 24 |
| 6 | [Odczyty i pomiary (`Query Parm`)](#strona-6) | Użytkownik + Serwis | 95 | 29 | 66 |
| 7 | [Zegar i harmonogramy (`TimeEdit`)](#strona-7) | Użytkownik + Serwis | 111 | 0 | 111 |
| 8 | [Sprężarka BLDC (`BLDC Compressor` — `ignore: true`)](#strona-8) | Ukryta / `ignore` | 7 | 0 | 7 |
| 9 | [Zawór EEV (`EVO OnBoard` — `ignore: true`)](#strona-9) | Ukryta / `ignore` | 13 | 0 | 13 |
| 10 | [Alarmy i błędy (`Error Info`)](#strona-10) | Użytkownik + Serwis | 177 | 0 | 177 |
| 11 | [Krzywe pogodowe i tryb wentylatora (`Fan Mode`)](#strona-11) | Serwis (`0088`/`01CC`) | 43 | 24 | 19 |
| 12 | [Tryb sprężarki / wtrysk pary EVI (`Comp Mode`)](#strona-12) | Ukryta / `ignore` | 21 | 0 | 21 |

> **Uwaga o snapshotach EW11 w [`proxy/sprsun_proxy.py`](../proxy/sprsun_proxy.py):** nagłówek `SNAPSHOT_HDR` (`00 01 01 00 00 00 6e bd e6`) zaczyna odczyt od bloku FC 1 Coils `0..109` (pokrywa wszystkie 82 cewki z tej mapy). Wyższe adresy FC 2 (`0..239`) oraz FC 3 (`0..597`) wymagają zweryfikowania w logach/cache `sprsun-proxy`, czy mieszczą się w 9-blokowym snapshocie zwracanym przez EW11.

## 2. Wykryte rozbieżności w obecnym mapowaniu

Porównanie obecnej konfiguracji [`proxy/sprsun_proxy.py`](../proxy/sprsun_proxy.py) oraz encji w `custom_components/sunex_nexus/` z oficjalnym `pk_json` ujawniło **3 krytyczne niezgodności** oraz kilka drobnych różnic w zakresach nastaw:

### Krytyczne niezgodności (błędne adresy / znaczenie rejestrów)

1. **`DI 0` (`flow_0` / *Przepływ wody*)** — w `pk_json` **`DI 0`** (`2_0x0000`) to **Jednostka WŁ/WYŁ** (`On/Off`). Rzeczywisty czujnik przepływu wody (**`ID1: WE Przepływ`**) znajduje się pod adresem **`DI 1`** (`2_0x0001`, uwaga: domyślnie w `menu_pol` `0=WŁ., 1=WYŁ.`, zależnie od cewki konfiguracji NO/NC `Coil 16`).
2. **`DI 6` (`compressor_6` / *Praca sprężarki*)** — w `pk_json` **`DI 6`** (`2_0x0006`) to **DO2: Niskie obroty wentylatora** (`D02: Fan low speed`). Rzeczywista flaga pracy sprężarki (**`sprężarka`** / `Comp.`) znajduje się pod adresem **`DI 179`** (`2_0x00B3`), obok `DI 178` (pompa obiegowa) i `DI 180` (wentylator).
3. **`H[208]` (`eev2_steps_208` / *Zawór EEV 2*)** — w `pk_json` **`H[208]`** (`0x00D0`) to **Przegrzanie na sprężaniu** (`DscgSH`, `int16`, skala `0.1`, czyli K / °C), a nie pozycja drugiego zaworu EEV. Wartością otwarcia EEV jest `H[207]` (*Otwarcie EEV*, `uint16`, skala `1`).

### Drobne różnice w zakresach i typach (`number.py` / `sprsun_proxy.py`)

- **`H[5]` (*Histereza stop CWU*) i `H[7]` (*Histereza stop CO*):** w `pk_json` `max = 5` (w `number.py`: `10.0`).
- **`H[8]` (*Regulator PID: Kp*):** w `pk_json` `min = 1, max = 999` (`k=0.1`, w `number.py`: `0.5..50.0`).
- **`H[9]` (*PID Ti*) i `H[10]` (*PID Td*):** w `pk_json` `max = 9999` (w `number.py`: `999`).
- **`H[13]` (*Opóźnienie sprężarki / grzałki*):** w `pk_json` nazywa się `Opóźnienie Sprężarki` (`E/H Comp. delay`), `max = 999` (w `number.py`: `120`).
- **`H[14]` (*Temp. załączenia grzałki*):** w `pk_json` zakres `-30..20` (w `number.py`: `-25..15`).
- **Limity dynamiczne `0x0048` / `0x0049`:** `H[1]` (*CO*), `H[3]` (*CWU*) oraz punkty `Y` krzywych `H[291..296]`, `H[337..338]` mają w `pk_json` `max = "0x0049"` (odwołanie do `H[73]` *Max Temp Grzania*), a `H[2]` (*Chłodzenie*) ma `min = "0x0048"` (`H[72]` *Min Temp Chłodzenia*).
- **`H[333]` (`power_kw_333`) i `H[335]` (`current_a_335`):** w `pk_json` mają typ `int16` (w `sprsun_proxy.py` czytane jako `u16`).

## 3. Najciekawsze brakujące rejestry (kandydaci do wdrożenia)

| Kategoria | Rejestr | Nazwa w `pk_json` | Typ / R/W | Znaczenie / zastosowanie w HA |
| :--- | :--- | :--- | :---: | :--- |
| Status pracy | `H[217]` (`0x00D9`) | `UnitStatus` / Status | `uint16` R | 12 stanów pracy jednostki (`0=prepare`, `1=WŁ.`, `2=AlarmWYŁ.`, `5=BezpieczWYŁ.`, `8=OchronaZamarzanie`, `11=Sterylizacja` itd.) — w aplikacji też stan `12` |
| Status pracy | `H[215]` (`0x00D7`) | Wybor Trybu Pracy | `enum` R | Aktualnie wykonywany tryb (`0=Chłodzenie`, `1=Grzanie`, `2=CWU`) — przydatne w trybach mieszanych `CWU+Grzanie` / `CWU+Chłodzenie` |
| Odszranianie | `DI 237` (`2_0x00ED`) | `Run_DFC` | `bool` R | Aktywny cykl odszraniania (Defrosting running) |
| Odszranianie | `Coil 105` (`1_0x0069`) | Odszranianie ręczne | `bool` R/W | Ręczne wyzwolenie odszraniania |
| Alarmy | `Coil 41` (`AlrmResByBms`) | Reset Alarmu | `bool` R/W | Kasowanie alarmów przez BMS/HA |
| Alarmy | `DI 13..177`, `188..212`, `239` | `AL001..AL174` + `Al_*` | `bool` R | Ponad 170 indywidualnych flag alarmów (czujniki, przepływ, falownik, EVI, wysokie/niskie ciśnienie) |
| Wejścia/wyjścia | `DI 1` (`2_0x0001`) | `ID1: WE Przepływ` | `bool` R | Poprawny czujnik przepływu wody (zamiast błędnego `DI 0`) |
| Wejścia/wyjścia | `DI 179` (`2_0x00B3`) | `sprężarka` (`Comp.`) | `bool` R | Poprawny stan pracy sprężarki (zamiast błędnego `DI 6`) |
| Wejścia/wyjścia | `DI 7`, `DI 8`, `DI 9`, `DI 12` | `D03..D09` | `bool` R | Wyjścia przekaźnikowe: zawór 4D (`DI 7`), pompa obiegowa (`DI 8`), grzałka tacy (`DI 9`), grzałka elektr. (`DI 12`) |
| Smart Grid | `DI 4`, `DI 187` | `SG_Signal`, `EVU_Signal` | `bool` R | Wejścia taryfowe / Smart Grid Ready |
| Sterowanie | `Coil 38`, `Coil 39` | Plan Tygodniowy / Godz-Temp | `bool` R/W | Włączniki wbudowanych harmonogramów w sterowniku Carel |
| Sterowanie | `Coil 52` (`1_0x0034`) | Temperaturowy Przeł. Grzanie/Chłodz. | `bool` R/W | Włączenie auto-przełączania na bazie `H[297]`/`H[298]` |
| Sterowanie | `H[11]`, `H[12]` | Tryb Pompy / Tryb Wentylatora | `enum` R/W | Pompa (`Always`/`Demand`/`Interval`), wentylator (`Turbo`/`Sleep`/`ECO`/`HI-COP`) |
| Sterylizacja | `H[471..477]` | Harmonogram i temp. sterylizacji | `float`/`uint16` R/W | Docelowa temp. końca (`30..70 °C`), dzień tygodnia, godzina startu i końca |
| Motogodziny | `H[364]`, `H[366]`, `H[368]`, `H[370]` | `Working hours.*` | `uint32` R | Czas pracy pompy obiegowej, sprężarki, wentylatora i zaworu 3D (2 rejestry na licznik) |
| Przepływ / Energia | `H[372]`, `H[382..389]`, `H[401..413]` | `WaterFlowValue`, licznik energii, `Unit_COP` | `float`/`int16` R | Przepływ wody (`L/h`), moc czynna (`kW`), zużycie (`kWh`), `Unit_COP` i zużycie dzienne 1..7 dni (dla modeli/konfiguracji z licznikiem) |

## 4. Pełna mapa rejestrów wg zakładek aplikacji

Legenda kolumny **Status**: `✅` = już zmapowany w `ha-sunex-nexus`, `—` = jeszcze niezmapowany.

<a id="strona-1"></a>

### Strona 1: Parametry użytkownika (`User Mask`) (36 parametrów)

| Status | FC | Adres | Nazwa techniczna | Typ / R/W | Skala / Zakres | Jedn. | Opis (PL / EN) | Wartości (menu) |
| :---: | :---: | :---: | :--- | :---: | :--- | :---: | :--- | :--- |
| ✅ | FC 3 | `0` (`0x0000`) | `coolheat_mode` | `uint16` / `w` | k=1, [0..4] | — | Tryb Pracy / *Work mode select* | `0`: Chłodzenie, `1`: Grzanie, `2`: CWU, `3`: CWU+Chłodzenie, `4`: CWU+Grzanie |
| ✅ | FC 3 | `1` (`0x0001`) | `heat_set_temp` | `int16` / `w` | k=0.1, [10..0x0049] | — | Temperatura Grzania / *Heating setp.* | — |
| ✅ | FC 3 | `2` (`0x0002`) | `refd_set_temp` | `int16` / `w` | k=0.1, [0x0048..40] | — | Temperatura Chłodzenia / *Cooling setp.* | — |
| ✅ | FC 3 | `3` (`0x0003`) | `water_heat_set_temp` | `int16` / `w` | k=0.1, [10..0x0049] | — | Temperatura CWU / *Hotwater setp.* | — |
| ✅ | FC 3 | `4` (`0x0004`) | `0x0004` | `int16` / `w` | k=0.1, [1..15] | — | Delta Temp. CWU / *Hot watet setp. Temp. diff.* | — |
| ✅ | FC 3 | `5` (`0x0005`) | `0x0005` | `int16` / `w` | k=0.1, [0..5] | — | Stop Delta Temp. CWU / *Stop temp. diff.* | — |
| ✅ | FC 3 | `6` (`0x0006`) | `0x0006` | `int16` / `w` | k=0.1, [1..15] | — | Delta Temp. Grzania / *Cool and heat mode Temp. diff.* | — |
| ✅ | FC 3 | `7` (`0x0007`) | `0x0007` | `int16` / `w` | k=0.1, [0..5] | — | Stop Delta Temp. Grzania / *Stop temp. diff.* | — |
| ✅ | FC 3 | `8` (`0x0008`) | `0x0008` | `int16` / `w` | k=0.1, [1..999] | — | Kp Regulatora / *Kp* | — |
| ✅ | FC 3 | `9` (`0x0009`) | `0x0009` | `uint16` / `w` | k=1, [0..9999] | — | Ti Regulatora / *Intergral* | — |
| ✅ | FC 3 | `10` (`0x000A`) | `0x000A` | `uint16` / `w` | k=1, [0..9999] | — | Td Regulatora / *Differential* | — |
| — | FC 3 | `11` (`0x000B`) | `0x000B` | `enum` / `w` | k=0, [0..2] | — | Tryb Pompy Obiegowej / *Pump work* | `0`: Zawórsze, `1`: Ustaw, `2`: Przedział |
| — | FC 3 | `12` (`0x000C`) | `0x000C` | `enum` / `w` | k=0, [0..3] | — | Tryb Wentylatora / *Fan mode* | `0`: Turbo, `1`: Dospać, `2`: EKO, `3`: HI-COP |
| — | FC 1 | `1` (`0x0001`) | `1_0x0001` | `bool` / `w` | — | — | Grzałka Sprężarki / *Enable chassis/crack heater* | `0`: N, `1`: T |
| ✅ | FC 3 | `13` (`0x000D`) | `0x000D` | `uint16` / `w` | k=1, [0..999] | — | Opóźnienie Sprężarki / *E/H Comp. delay* | — |
| ✅ | FC 3 | `14` (`0x000E`) | `0x000E` | `int16` / `w` | k=0.1, [-30..20] | — | Temp. Wł. Grzałki / *Ext. temp. setp.* | — |
| ✅ | FC 3 | `15` (`0x000F`) | `0x000F` | `int16` / `w` | k=0.1, [2..15] | — | Delta Temp Pompy Obieg / *Delta temp. set* | — |
| — | FC 1 | `2` (`0x0002`) | `1_0x0002` | `bool` / `w` | — | — | Auto Start | `0`: N, `1`: T |
| — | FC 1 | `34` (`0x0022`) | `1_0x0022` | `bool` / `w` | — | — | Sieś WŁ/WYŁ / *Network  EN* | `0`: N, `1`: T |
| — | FC 1 | `35` (`0x0023`) | `1_0x0023` | `bool` / `w` | — | — | Ustawienia Sieciowe / *Network  Settings* | `0`: Slave, `1`: Master |
| — | FC 1 | `38` (`0x0026`) | `1_0x0026` | `bool` / `w` | — | — | Plan Tygodniowy / *Timezone onoff* | `0`: N, `1`: T |
| — | FC 1 | `39` (`0x0027`) | `1_0x0027` | `bool` / `w` | — | — | Plan Godz-Temp / *Timezone setpoint* | `0`: N, `1`: T |
| ✅ | FC 1 | `40` (`0x0028`) | `power` | `bool` / `w` | — | — | Zasilanie WŁ/WYŁ / *Unit on/off* | `0`: WYŁ., `1`: WŁ. |
| — | FC 1 | `42` (`0x002A`) | `en_three_valve` | `bool` / `w` | — | — | Tryb Pracy / *Unit mode* | `0`: TwoUnit, `1`: ThreeUnit |
| — | FC 1 | `52` (`0x0034`) | `1_0x0034` | `bool` / `w` | — | — | Temperaturowy Przeł. Grzanie/Chłodz. / *Enable AmbTemp Switch* | `0`: Disable, `1`: Enable |
| ✅ | FC 3 | `297` (`0x0129`) | `0x0129` | `int16` / `w` | k=0.1 | — | Przełączająca Temp Zewn / *AmbTemp Switch Setp.* | — |
| ✅ | FC 3 | `298` (`0x012A`) | `0x012A` | `int16` / `w` | k=0.1 | — | Delta Temp. Przełączającej / *Amb Temp. diff* | — |
| — | FC 3 | `299` (`0x012B`) | `0x012B` | `uint16` / `w` | k=1 | — | Wewnętrzny Start Pompy / *Pump Start internal* | — |
| — | FC 3 | `323` (`0x0143`) | `0x0143` | `uint16` / `w` | k=1 | — | En_AuxHeat | `0`: Disable, `1`: Hotwater, `2`: Heating, `3`: All, `4`: separate |
| — | FC 3 | `471` (`0x01D7`) | `0x01D7` | `float` / `w` | k=1, [30..70] | — | Temperatura końca sterylizacji / *Temperature setting of end sterilization* | — |
| — | FC 3 | `473` (`0x01D9`) | `0x01D9` | `uint16` / `w` | k=1, [1..7] | — | Dzień tygodnia / *Weekly cycle day setting* | — |
| — | FC 3 | `474` (`0x01DA`) | `0x01DA` | `uint16` / `w` | k=1, [0..23] | — | Start sterylizacji - godz. / *Start sterilization period - hours* | — |
| — | FC 3 | `475` (`0x01DB`) | `0x01DB` | `uint16` / `w` | k=1, [0..59] | — | Start sterylizacji - min. / *Start sterilization period - minutes* | — |
| — | FC 3 | `476` (`0x01DC`) | `0x01DC` | `uint16` / `w` | k=1, [0..23] | — | Koniec sterylizacji - godz / *End sterilization period - hours* | — |
| — | FC 3 | `477` (`0x01DD`) | `0x01DD` | `uint16` / `w` | k=1, [0..59] | — | Koniec sterylizacji - min. / *End sterilization period - minutes* | — |
| ✅ | FC 1 | `109` (`0x006D`) | `1_0x006D` | `bool` / `w` | — | — | Sterylizacja włączona / *Sterilization enable* | `0`: N, `1`: Y |

<a id="strona-2"></a>

### Strona 2: Odszranianie (`Defrost`) (40 parametrów)

| Status | FC | Adres | Nazwa techniczna | Typ / R/W | Skala / Zakres | Jedn. | Opis (PL / EN) | Wartości (menu) |
| :---: | :---: | :---: | :--- | :---: | :--- | :---: | :--- | :--- |
| — | FC 1 | `36` (`0x0024`) | `1_0x0024` | `bool` / `w` | — | — | Odmrażanie / *Defrost EN* | `0`: N, `1`: T |
| — | FC 3 | `77` (`0x004D`) | `0x004D` | `int16` / `w` | k=0.1, [30..90] | — | Odszran - Min Prędk. / *Defrost Min. speed when change* | — |
| — | FC 3 | `78` (`0x004E`) | `0x004E` | `uint16` / `w` | k=1, [0..480] | — | Odszran- otwarcie EEV / *Defrost EEV opening* | — |
| — | FC 3 | `79` (`0x004F`) | `0x004F` | `uint16` / `w` | k=1, [0..480] | — | Otwarc EEV po Zakoncz Odszran / *EEV opening when defrost quit* | — |
| — | FC 3 | `80` (`0x0050`) | `0x0050` | `uint16` / `w` | k=1, [0..999] | — | Czas otwarcia EEV / *EEV opening keep time* | — |
| — | FC 3 | `81` (`0x0051`) | `0x0051` | `int16` / `w` | k=0.1, [30..120] | — | Prędk Sprężarki Odszran. / *Compressor speed for defrost* | — |
| — | FC 3 | `82` (`0x0052`) | `0x0052` | `int16` / `w` | k=0.1, [0..100] | — | Prędk Pompy Obieg Odszran. / *Pump speed for defrost* | — |
| — | FC 3 | `83` (`0x0053`) | `0x0053` | `int16` / `w` | k=0.1, [-20..30] | — | Nastawa Start Odszran. / *Defrost start setpoint* | — |
| — | FC 3 | `84` (`0x0054`) | `0x0054` | `int16` / `w` | k=0.1, [0..30] | — | Nastawa Koniec Odszran. / *Defrost end setpoint* | — |
| — | FC 3 | `85` (`0x0055`) | `0x0055` | `int16` / `w` | k=0.1, [-30..30] | — | Nastawa Temp Zewn Odszran. / *Defrost Amb. setpoint* | — |
| — | FC 3 | `86` (`0x0056`) | `0x0056` | `int16` / `w` | k=0.1, [1..30] | — | Rozn Temp Otocz - Temp Parown / *Defrost Amb and coil T.diff.* | — |
| — | FC 3 | `87` (`0x0057`) | `0x0057` | `uint16` / `w` | k=1, [0..90] | — | Opóźnienie Odmrażania / *Defrost delay* | — |
| — | FC 3 | `88` (`0x0058`) | `0x0058` | `uint16` / `w` | k=1, [1..99] | — | Min Czas Odmrażania / *Defrost min. time* | — |
| — | FC 3 | `89` (`0x0059`) | `0x0059` | `uint16` / `w` | k=1, [1..99] | — | Max Czas Odmrażania / *Defrost max. time* | — |
| — | FC 3 | `90` (`0x005A`) | `0x005A` | `uint16` / `w` | k=1, [0..480] | — | Interwal Odmrażania / *Defrost interval time* | — |
| — | FC 3 | `91` (`0x005B`) | `0x005B` | `uint16` / `w` | k=1, [1..999] | — | Auto Odszranianie - co / *Automatic defrost every* | — |
| — | FC 3 | `92` (`0x005C`) | `0x005C` | `uint16` / `w` | k=1, [0..99] | — | Start Odszraniania / *Start defrost* | — |
| — | FC 3 | `93` (`0x005D`) | `0x005D` | `uint16` / `w` | k=1, [0..99] | — | Stop Odszraniania / *Stop defrost* | — |
| — | FC 3 | `94` (`0x005E`) | `0x005E` | `uint16` / `w` | k=1, [0..999] | — | Czas Kapania / *Dripping time* | — |
| — | FC 3 | `95` (`0x005F`) | `0x005F` | `int16` / `w` | k=0.1, [0..40] | — | Nast. Cisn Sprężania / *Discharge Press. setp* | — |
| — | FC 3 | `96` (`0x0060`) | `0x0060` | `int16` / `w` | k=0.1, [0..10] | — | Delta / *Diff.* | — |
| — | FC 1 | `37` (`0x0025`) | `1_0x0025` | `bool` / `w` | — | — | Kompensja Presostatu Odmrażania / *Defrost switch press Compensation* | `0`: N, `1`: T |
| — | FC 3 | `97` (`0x0061`) | `0x0061` | `int16` / `w` | k=0.1, [0..40] | — | ciśnienie Sprężarki / *Exhaust pressure* | — |
| — | FC 3 | `98` (`0x0062`) | `0x0062` | `int16` / `w` | k=0.1, [0..30] | — | ciśnienie Ssania / *Suction pressure* | — |
| — | FC 1 | `105` (`0x0069`) | `1_0x0069` | `bool` / `w` | — | — | Odszranianie ręczne / *Manual defrosting* | `0`: N, `1`: Y |
| — | FC 3 | `428` (`0x01AC`) | `0x01AC` | `int16` / `w` | k=0.1, [0..30] | ℃ | Dfrost amb. and Evap Delta Temp 1 | — |
| — | FC 3 | `429` (`0x01AD`) | `0x01AD` | `int16` / `w` | k=0.1, [0..30] | ℃ | Dfrost amb. And Evap Delta Temp 2 | — |
| — | FC 3 | `430` (`0x01AE`) | `0x01AE` | `int16` / `w` | k=0.1, [0..30] | ℃ | Dfrost amb. And Evap Delta Temp 3 | — |
| — | FC 3 | `431` (`0x01AF`) | `0x01AF` | `int16` / `w` | k=0.1, [0..30] | — | Dfrost Suction SupHeat 1 | — |
| — | FC 3 | `478` (`0x01DE`) | `0x01DE` | `int16` / `w` | k=0.1, [-99..99] | ℃ | Amb.step1.for defrost | — |
| — | FC 3 | `479` (`0x01DF`) | `0x01DF` | `int16` / `w` | k=0.1, [-99..99] | ℃ | Amb.step2.for defrost | — |
| — | FC 3 | `480` (`0x01E0`) | `0x01E0` | `int16` / `w` | k=0.1, [0..99] | ℃ | Start delta temp.1 for defrost | — |
| — | FC 3 | `481` (`0x01E1`) | `0x01E1` | `int16` / `w` | k=0.1, [0..99] | ℃ | Start delta temp.2 for defrost | — |
| — | FC 3 | `482` (`0x01E2`) | `0x01E2` | `uint16` / `w` | k=1, [0..999] | — | Interval time 1 for defrost | — |
| — | FC 3 | `483` (`0x01E3`) | `0x01E3` | `uint16` / `w` | k=1, [0..999] | — | Interval time 2 for defrost | — |
| — | FC 3 | `484` (`0x01E4`) | `0x01E4` | `int16` / `w` | k=1, [0..999] | — | Low temp.run exceeds | — |
| — | FC 2 | `237` (`0x00ED`) | `2_0x00ED` | `bool` / `r` | — | — | Run_DFC | `0`: OFF, `1`: ON |
| — | FC 3 | `485` (`0x01E5`) | `0x01E5` | `int16` / `w` | k=1, [0..999] | — | Comp.run exceeds | — |
| — | FC 3 | `494` (`0x01EE`) | `0x01EE` | `int16` / `w` | k=0.1, [0..30] | — | Dfrost Suction SupHeat 2 | — |
| — | FC 3 | `495` (`0x01EF`) | `0x01EF` | `int16` / `w` | k=0.1, [0..30] | — | Dfrost Suction SupHeat 3 | — |

<a id="strona-3"></a>

### Strona 3: Pozostałe parametry / instalator (`Other Parm`) (156 parametrów)

| Status | FC | Adres | Nazwa techniczna | Typ / R/W | Skala / Zakres | Jedn. | Opis (PL / EN) | Wartości (menu) |
| :---: | :---: | :---: | :--- | :---: | :--- | :---: | :--- | :--- |
| — | FC 3 | `27` (`0x001B`) | `0x001B` | `enum` / `w` | k=0, [0..1] | — | Temp_Target_Select | `0`: Inlet water temp., `1`: Outlet water temp. |
| — | FC 1 | `15` (`0x000F`) | `1_0x000F` | `bool` / `w` | — | — | Sieć BMS / *BMS Network* | `0`: Disable, `1`: Enable |
| — | FC 3 | `28` (`0x001C`) | `0x001C` | `int16` / `w` | k=0.1, [2..15] | — | Delta Temp Zas/Powr / *In/Out Delta temp. setp.* | — |
| — | FC 3 | `29` (`0x001D`) | `0x001D` | `int16` / `w` | k=0.1, [-99..99] | — | Dolna Gran Temp Zasil / *OutLow temp. setp.* | — |
| — | FC 3 | `30` (`0x001E`) | `0x001E` | `int16` / `w` | k=0.1, [-99..99] | — | Górna Gran Temp Zasil / *OutHigh temp. setp.* | — |
| — | FC 3 | `31` (`0x001F`) | `0x001F` | `uint16` / `w` | k=1, [0..999] | s | Opóźniony Start Zawór 3Drog / *Three valve Start delay* | — |
| — | FC 3 | `32` (`0x0020`) | `0x0020` | `uint16` / `w` | k=1, [0..999] | s | Opóźniony Stop Zawór 3Drog / *Three valve Stop delay* | — |
| — | FC 3 | `33` (`0x0021`) | `0x0021` | `int16` / `w` | k=0.1, [0..100] | — | Prędk Start Pompy Obieg / *Pump Start speed* | — |
| — | FC 3 | `34` (`0x0022`) | `0x0022` | `uint16` / `w` | k=1, [0..999] | m | Opóźniony Start Pom Obieg / *Start  delay* | — |
| — | FC 3 | `35` (`0x0023`) | `0x0023` | `int16` / `w` | k=0.1, [0..100] | — | Prędk Max Pompy Obieg / *Pump Max. speed* | — |
| — | FC 3 | `36` (`0x0024`) | `0x0024` | `int16` / `w` | k=0.1, [0..100] | — | Prędk Min Pompy Obieg / *Min. speed* | — |
| — | FC 1 | `16` (`0x0010`) | `1_0x0010` | `bool` / `w` | — | — | 1 WE Przepływ / *1 Flow switch* | `0`: WYŁ., `1`: WŁ. |
| — | FC 1 | `17` (`0x0011`) | `1_0x0011` | `bool` / `w` | — | — | 2 WE Sieć / *2 Linkage switch* | `0`: WYŁ., `1`: WŁ. |
| — | FC 1 | `18` (`0x0012`) | `1_0x0012` | `bool` / `w` | — | — | 3 WE Sieć A/C / *3 A/C Linkage switch* | `0`: WYŁ., `1`: WŁ. |
| — | FC 1 | `19` (`0x0013`) | `1_0x0013` | `bool` / `w` | — | — | 5 WE Fazy / *5 Phase. switch* | `0`: WYŁ., `1`: WŁ. |
| — | FC 1 | `20` (`0x0014`) | `1_0x0014` | `bool` / `w` | — | — | 1 WY Wysoka Prędość Wentylatora / *1 Fan high spped* | `0`: WYŁ., `1`: WŁ. |
| — | FC 1 | `21` (`0x0015`) | `1_0x0015` | `bool` / `w` | — | — | 2 WY Niska Prędość Wentylatora / *2 Fan low speed* | `0`: WYŁ., `1`: WŁ. |
| — | FC 1 | `22` (`0x0016`) | `1_0x0016` | `bool` / `w` | — | — | 3 WY Zawór 4 Drogowy / *3 4 way valve* | `0`: WYŁ., `1`: WŁ. |
| — | FC 1 | `23` (`0x0017`) | `1_0x0017` | `bool` / `w` | — | — | 4 WY Pompa Obiegowa / *4 Pump* | `0`: WYŁ., `1`: WŁ. |
| — | FC 1 | `24` (`0x0018`) | `1_0x0018` | `bool` / `w` | — | — | 5 WY Grzałka Obudowy / *5 Chassis heater* | `0`: WYŁ., `1`: WŁ. |
| — | FC 1 | `25` (`0x0019`) | `1_0x0019` | `bool` / `w` | — | — | 6 WY Grzałka Sprężarki / *6 Crank heater* | `0`: WYŁ., `1`: WŁ. |
| — | FC 1 | `26` (`0x001A`) | `1_0x001A` | `bool` / `w` | — | — | 7 WY Zawórór 3 Drogowy / *7 Three valve* | `0`: WYŁ., `1`: WŁ. |
| — | FC 1 | `27` (`0x001B`) | `1_0x001B` | `bool` / `w` | — | — | 8 WY Pompa / *8 Terminal Pump* | `0`: WYŁ., `1`: WŁ. |
| — | FC 1 | `28` (`0x001C`) | `1_0x001C` | `bool` / `w` | — | — | 9 WY Grzałka / *9 Heater* | `0`: WYŁ., `1`: WŁ. |
| — | FC 3 | `37` (`0x0025`) | `0x0025` | `int16` / `w` | k=0.1, [-99..99] | — | Limit MinCiśnien. Ssania / *EEV evap. press. probe Min.* | — |
| — | FC 3 | `38` (`0x0026`) | `0x0026` | `int16` / `w` | k=0.1, [-99..99] | — | Limit MaxCiśnien. Ssania / *EEV evap. press. probe Max.* | — |
| — | FC 3 | `39` (`0x0027`) | `0x0027` | `int16` / `w` | k=0.1, [-99..99] | — | Limit MinCiśnien Tłoczenia / *EEV disc. press. probe Min.* | — |
| — | FC 3 | `40` (`0x0028`) | `0x0028` | `int16` / `w` | k=0.1, [-99..99] | — | Limit MaxCiśnien. Tłoczen / *EEV disc. press. probe Max.* | — |
| — | FC 1 | `29` (`0x001D`) | `1_0x001D` | `bool` / `w` | — | — | Tryb EEV2 / *EVI management Enable vaporInj* | `0`: Enable, `1`: Disable |
| — | FC 1 | `30` (`0x001E`) | `1_0x001E` | `bool` / `w` | — | — | Wtrysk Pary / *EEV2_control_mode* | `0`: Input, `1`: Output |
| — | FC 3 | `41` (`0x0029`) | `0x0029` | `int16` / `w` | k=0.1, [-99..99] | Min | Limit Min Ciśn. EVI / *EVI evap.press.probe* | — |
| — | FC 3 | `42` (`0x002A`) | `0x002A` | `int16` / `w` | k=0.1, [-99..99] | Max | Limit Max Ciśn. EVI / *EVI evap.press.probe* | — |
| — | FC 3 | `43` (`0x002B`) | `0x002B` | `int16` / `w` | k=0.1, [0..999] | — | Prędkość Sprężarki / *VapInjRotSpeedSet* | — |
| — | FC 3 | `44` (`0x002C`) | `0x002C` | `int16` / `w` | k=0.1, [0..999] | — | Nastawa przegrzania Wylotu / *VapInjDischSHSet* | — |
| — | FC 3 | `45` (`0x002D`) | `0x002D` | `int16` / `w` | k=0.1, [0..999] | — | Odchylenie przegrzania Wylotu / *VapInjDischSHDiff* | — |
| — | FC 3 | `46` (`0x002E`) | `0x002E` | `int16` / `w` | k=0.1, [-999..999] | — | Nastawa / *Set ponit* | — |
| — | FC 3 | `47` (`0x002F`) | `0x002F` | `int16` / `w` | k=0.1, [-999..999] | — | Delta / *Diff* | — |
| — | FC 3 | `48` (`0x0030`) | `0x0030` | `int16` / `w` | k=0.1, [-999..999] | — | Nastawa / *Set ponit* | — |
| — | FC 3 | `49` (`0x0031`) | `0x0031` | `int16` / `w` | k=0.1, [-999..999] | — | Delta / *Diff* | — |
| — | FC 3 | `213` (`0x00D5`) | `0x00D5` | `uint16` / `w` | k=1, [0..60] | s | OpóźnionyWył Wentylat / *Fan delay Delay off* | — |
| — | FC 3 | `214` (`0x00D6`) | `0x00D6` | `uint16` / `w` | k=1, [0..120] | m | Opóźniony Wył Syst Antyzamarzania / *Antifreeze prevent Sys. off delay time* | — |
| — | FC 1 | `31` (`0x001F`) | `1_0x001F` | `bool` / `w` | — | — | Odzysk Oleju / *En. Oil function* | `0`: N, `1`: T |
| — | FC 3 | `50` (`0x0032`) | `0x0032` | `int16` / `w` | k=0.1, [0..99] | — | Powrót Oleju min. Req. thrs. / *Oil return min. Req. thrs.* | — |
| — | FC 3 | `51` (`0x0033`) | `0x0033` | `int16` / `w` | k=0.1, [0..99] | — | Powrót Oleju Min Prędk / *Oil return min.Speed* | — |
| — | FC 3 | `52` (`0x0034`) | `0x0034` | `uint16` / `w` | k=1, [10..999] | — | Powrót Oleju Opóźniony (min) / *Oil return act. delay* | — |
| — | FC 3 | `53` (`0x0035`) | `0x0035` | `int16` / `w` | k=0.1, [0..200] | — | Powrót Oleju Obr Spręż / *Oil return comp speed* | — |
| — | FC 3 | `54` (`0x0036`) | `0x0036` | `uint16` / `w` | k=1, [1..99] | — | Powrót Oleju Czas / *Oil return time* | — |
| — | FC 3 | `55` (`0x0037`) | `0x0037` | `int16` / `w` | k=0.1, [0..120] | — | Max Prędk odz.oleju i odmrażania / *Oilrecover and defrost max speed set* | — |
| — | FC 3 | `56` (`0x0038`) | `0x0038` | `int16` / `w` | k=0.1, [0..999] | — | Nastawa dolna wentylatora / *low fan ambient set* | — |
| — | FC 3 | `57` (`0x0039`) | `0x0039` | `int16` / `w` | k=0.1, [0..999] | — | Delta górna wentylatora / *high fan ambient diff* | — |
| — | FC 3 | `58` (`0x003A`) | `0x003A` | `int16` / `w` | k=0.1, [0..99] | — | Nastawa ciśnienia rozladowania / *discharge press set* | — |
| — | FC 3 | `59` (`0x003B`) | `0x003B` | `int16` / `w` | k=0.1, [0..99] | — | Delta ciśnienia otwarcia / *open press diff* | — |
| — | FC 3 | `60` (`0x003C`) | `0x003C` | `int16` / `w` | k=0.1, [0..99] | — | Delta ciśnienia zamkniecia / *close press diff* | — |
| — | FC 3 | `61` (`0x003D`) | `0x003D` | `int16` / `w` | k=0.1, [0..99] | — | Nastawa ciśnienia ssania / *suction press set* | — |
| — | FC 3 | `62` (`0x003E`) | `0x003E` | `int16` / `w` | k=0.1, [0..99] | — | Delta ciśnienia otwarcia / *open press diff* | — |
| — | FC 3 | `63` (`0x003F`) | `0x003F` | `int16` / `w` | k=0.1, [0..99] | — | Delta ciśnienia zamykania / *close press diff* | — |
| — | FC 3 | `64` (`0x0040`) | `0x0040` | `uint32` / `w` | k=1, [0..999] | — | Adres wentylatora / *Fan address* | — |
| — | FC 3 | `66` (`0x0042`) | `0x0042` | `int16` / `w` | k=0.1, [0..9999] | — | Min Obr Wentylat % / *DC Fan_min_rpm%* | — |
| — | FC 3 | `67` (`0x0043`) | `0x0043` | `int16` / `w` | k=0.1, [0..9999] | — | Max Obr. Wentylat % / *DC Fan_max_rpm%* | — |
| — | FC 1 | `32` (`0x0020`) | `1_0x0020` | `bool` / `w` | — | — | Wentylator / *DC Fan_EN* | `0`: N, `1`: T |
| — | FC 3 | `68` (`0x0044`) | `0x0044` | `int16` / `w` | k=0.1, [0..9999] | — | Limit alarmu Obr Wentylatora / *DC Fan_Alarm diff* | — |
| — | FC 3 | `69` (`0x0045`) | `0x0045` | `uint16` / `w` | k=1, [0..999] | — | Opóźnienie Alarmu Wentylatora / *DC Fan_Alarm delay* | — |
| — | FC 3 | `70` (`0x0046`) | `0x0046` | `int16` / `w` | k=0.1, [0..100] | — | Min Obr Wentylatora / *DC Fan_min_speed* | — |
| — | FC 1 | `33` (`0x0021`) | `1_0x0021` | `bool` / `w` | — | — | Alarm Wentylatora Brak Komunikacji / *DC Fan commum alarm stop* | `0`: N, `1`: T |
| — | FC 3 | `71` (`0x0047`) | `0x0047` | `int16` / `w` | k=0.1, [0..100] | — | Max Obr Wentylatora / *DC Fan_max_speed* | — |
| — | FC 3 | `72` (`0x0048`) | `0x0048` | `int16` / `w` | k=0.1, [-99..100] | — | Min Temp Chłodzenia / *Cool minimum set* | — |
| — | FC 3 | `73` (`0x0049`) | `0x0049` | `int16` / `w` | k=0.1, [-99..100] | — | Max Temp Grzania / *Heat maximum set* | — |
| — | FC 3 | `74` (`0x004A`) | `0x004A` | `uint32` / `w` | k=1, [1..207] | — | Adres BMS2 / *Address* | — |
| — | FC 3 | `76` (`0x004C`) | `0x004C` | `uint16` / `w` | k=1, [0..9999] | — | Zmień Haslo / *Insert new service passwoManufact* | — |
| — | FC 3 | `300` (`0x012C`) | `0x012C` | `int16` / `w` | k=0.1, [0..99] | — | Temp Wody A/C korekta / *A/C Water Temp correct* | — |
| — | FC 3 | `301` (`0x012D`) | `0x012D` | `int16` / `w` | k=0.1, [0..99] | — | Temp Wody Zasilania Korekta / *Outlet water Temp correct* | — |
| — | FC 3 | `302` (`0x012E`) | `0x012E` | `int16` / `w` | k=0.1, [0..99] | — | Temp Zewnetrzna Korekta / *Ambient Temp correct* | — |
| — | FC 3 | `303` (`0x012F`) | `0x012F` | `int16` / `w` | k=0.1, [0..99] | — | Temp Wylotu Gazu Korekta / *Outlet gas Temp correct* | — |
| — | FC 3 | `304` (`0x0130`) | `0x0130` | `int16` / `w` | k=0.1, [0..99] | — | Temp Dolotu Gazu Korekta / *Inlet gas Temp correct* | — |
| — | FC 3 | `305` (`0x0131`) | `0x0131` | `int16` / `w` | k=0.1, [0..99] | — | Czujnik wysokiego ciśnienia / *High pressure sensor* | — |
| — | FC 3 | `306` (`0x0132`) | `0x0132` | `int16` / `w` | k=0.1, [0..99] | — | Czujnik niskiego ciśnienia / *Low pressure sensor* | — |
| — | FC 3 | `307` (`0x0133`) | `0x0133` | `int16` / `w` | k=0.1, [0..99] | — | Temp CWU Korekta / *Hot water Temp correct* | — |
| — | FC 3 | `308` (`0x0134`) | `0x0134` | `int16` / `w` | k=0.1, [0..99] | — | Temp Parownika Korekta / *Air HE coil Temp correct* | — |
| — | FC 3 | `310` (`0x0136`) | `0x0136` | `int16` / `w` | k=0.1, [0..99] | — | Nast. P1 RoznTemp Rozladow. / *DeltaTemp Deload SetP1* | — |
| — | FC 3 | `311` (`0x0137`) | `0x0137` | `int16` / `w` | k=0.1, [0..99] | — | Nast. P2 RoznTemp Rozladow. / *DeltaTemp Deload SetP2* | — |
| — | FC 3 | `312` (`0x0138`) | `0x0138` | `int16` / `w` | k=0.1, [0..99] | — | Nast. P3 RoznTemp Rozladow. / *DeltaTemp Deload SetP3* | — |
| — | FC 3 | `313` (`0x0139`) | `0x0139` | `int16` / `w` | k=0.1, [0..99] | — | Nast. P1 WysTempWyj Rozlad. / *OutletHighTemp Deload SetP1* | — |
| — | FC 3 | `314` (`0x013A`) | `0x013A` | `int16` / `w` | k=0.1, [0..99] | — | Nast. P2 WysTempWyj Rozlad. / *OutletHighTemp Deload SetP2* | — |
| — | FC 3 | `315` (`0x013B`) | `0x013B` | `int16` / `w` | k=0.1, [0..99] | — | Nast. P3 WysTempWyj Rozlad. / *OutletHighTemp Deload SetP3* | — |
| — | FC 3 | `316` (`0x013C`) | `0x013C` | `int16` / `w` | k=0.1, [0..99] | — | Nast. P1 NisTempWyj Rozlad. / *OutletLowTemp Deload SetP1* | — |
| — | FC 3 | `317` (`0x013D`) | `0x013D` | `int16` / `w` | k=0.1, [0..99] | — | Nast. P2 NisTempWyj Rozlad. / *OutletLowTemp Deload SetP2* | — |
| — | FC 3 | `318` (`0x013E`) | `0x013E` | `int16` / `w` | k=0.1, [0..99] | — | Nast. P3 NisTempWyj Rozlad. / *OutletLowTemp Deload SetP3* | — |
| — | FC 3 | `319` (`0x013F`) | `0x013F` | `uint16` / `w` | k=1, [0..99] | — | Opóżnienie Rozladowania / *Deloading Delay* | — |
| — | FC 3 | `320` (`0x0140`) | `0x0140` | `uint16` / `w` | k=1 | — | Kod Rozladowania / *Deload Code* | `1`: Opóźnienie przy delta temperaturze, `2`: Opóźnienie przy niskiej temperaturze na wylocie, `3`: Opóźnienie przy wysokiej temperaturze na wylocie |
| — | FC 3 | `321` (`0x0141`) | `0x0141` | `uint16` / `w` | k=1 | s | Interwal Rozladowania / *Deload Interval* | — |
| — | FC 3 | `322` (`0x0142`) | `0x0142` | `int16` / `w` | k=1 | — | Prędkość Rozladowania / *Deload rate* | — |
| — | FC 3 | `324` (`0x0144`) | `0x0144` | `int16` / `w` | k=1 | — | Anty-zamarzanie / *Anti freeze CompReq* | — |
| ✅ | FC 3 | `325` (`0x0145`) | `SV_1` | `uint16` / `w` | k=1 | — | Wersja programu 1 / *Program version 1* | — |
| ✅ | FC 3 | `326` (`0x0146`) | `SV_2` | `uint16` / `w` | k=1 | — | Wersja programu 2 / *Program version 2* | — |
| ✅ | FC 3 | `327` (`0x0147`) | `SV_3` | `uint16` / `w` | k=1 | — | Wersja programu 3 / *Program version 3* | — |
| ✅ | FC 3 | `328` (`0x0148`) | `HV_1` | `uint16` / `w` | k=1 | — | Pompa Ciepla model 1 / *HeatPump model 1* | — |
| ✅ | FC 3 | `329` (`0x0149`) | `HV_2` | `uint16` / `w` | k=1 | — | Pompa Ciepla model 2 / *HeatPump model 2* | — |
| — | FC 3 | `330` (`0x014A`) | `0x014A` | `int16` / `w` | k=1 | m | Alarm_pumpoff_Time | — |
| — | FC 3 | `331` (`0x014B`) | `0x014B` | `uint16` / `w` | k=1 | m | Unit_StandBy_Anti_Delay | — |
| — | FC 3 | `332` (`0x014C`) | `0x014C` | `uint16` / `w` | k=1 | — | BLDC_Mng.MiscMng_PWRP1.Mng_WriteDefault | — |
| — | FC 1 | `55` (`0x0037`) | `1_0x0037` | `bool` / `w` | — | — | Enable_HotWater_mode_switch | `0`: Disable, `1`: Enable |
| — | FC 1 | `56` (`0x0038`) | `1_0x0038` | `bool` / `w` | — | — | Insert_POWER | `0`: Disable, `1`: Enable |
| — | FC 1 | `53` (`0x0035`) | `1_0x0035` | `bool` / `w` | — | — | Ochrona przed zamarzaniem 1 stopień / *Enable Antifreeze Prevent first* | `0`: Disable, `1`: Enable |
| — | FC 1 | `54` (`0x0036`) | `1_0x0036` | `bool` / `w` | — | — | Ochrona przed zamarzaniem 2 stopień / *Enable Antifreeze Prevent second* | `0`: Disable, `1`: Enable |
| — | FC 1 | `0` (`0x0000`) | `1_0x0000` | `bool` / `w` | — | — | Remain | `0`: N, `1`: Y |
| — | FC 1 | `63` (`0x003F`) | `1_0x003F` | `bool` / `w` | — | — | SG Function | `0`: Disable, `1`: Enable |
| — | FC 1 | `64` (`0x0040`) | `1_0x0040` | `bool` / `w` | — | — | SG++ hotwater heater | `0`: Off, `1`: On |
| — | FC 1 | `65` (`0x0041`) | `1_0x0041` | `bool` / `w` | — | — | Hotwater heater position | `0`: tank, `1`: pipe |
| — | FC 3 | `356` (`0x0164`) | `0x0164` | `int16` / `w` | k=1, [0..600] | S | SG mode change hood time | — |
| — | FC 3 | `357` (`0x0165`) | `0x0165` | `int16` / `w` | k=0.1, [56..70] | — | SG_Mode_W_TankSetP | — |
| — | FC 3 | `358` (`0x0166`) | `0x0166` | `int16` / `w` | k=0.1, [0..10] | — | SG+ Cooling setpoint offset | — |
| — | FC 3 | `359` (`0x0167`) | `0x0167` | `int16` / `w` | k=0.1, [0..10] | — | SG+ Heating setpoint offset | — |
| — | FC 3 | `360` (`0x0168`) | `0x0168` | `int16` / `w` | k=0.1, [0..10] | — | SG+ Hotwater setpoint offset | — |
| — | FC 3 | `361` (`0x0169`) | `0x0169` | `int16` / `w` | k=0.1, [0..10] | — | SG++ Cooling setpoint offset | — |
| — | FC 3 | `362` (`0x016A`) | `0x016A` | `int16` / `w` | k=0.1, [0..10] | — | SG++ Heating setpoint offset | — |
| — | FC 3 | `363` (`0x016B`) | `0x016B` | `int16` / `w` | k=0.1, [0..10] | — | SG++ Hotwater setpoint offset | — |
| — | FC 3 | `374` (`0x0176`) | `0x0176` | `float` / `w` | k=1, [0..999] | L/h | Alarm.WaterFlowAlarm_SetP | — |
| — | FC 3 | `386` (`0x0182`) | `0x0182` | `int16` / `w` | k=0.1, [0..10] | — | Unit Power Factor Setting | — |
| — | FC 1 | `66` (`0x0042`) | `1_0x0042` | `bool` / `w` | — | — | Alarm.WaterFlowAlarm_Switch | `0`: Switch, `1`: Flow |
| — | FC 1 | `67` (`0x0043`) | `1_0x0043` | `bool` / `w` | — | — | InputsCheck.EnableElectricMeter | `0`: Disable, `1`: Enable |
| — | FC 1 | `68` (`0x0044`) | `1_0x0044` | `bool` / `w` | — | — | InputsCheck.Meter_ResetPowerConsumption | `0`: N, `1`: Y |
| — | FC 1 | `74` (`0x004A`) | `1_0x004A` | `bool` / `w` | — | — | En_CNCGGIDU000CR | `0`: Enable, `1`: Disable |
| — | FC 1 | `75` (`0x004B`) | `1_0x004B` | `bool` / `w` | — | — | CNCGGIDU000CR.Coil1015_FloorHeat_Enable | `0`: Enable, `1`: Disable |
| — | FC 1 | `76` (`0x004C`) | `1_0x004C` | `bool` / `w` | — | — | CNCGGIDU000CR.Coil1020_Solar_Enable | `0`: Enable, `1`: Disable |
| — | FC 1 | `77` (`0x004D`) | `1_0x004D` | `bool` / `w` | — | — | CNCGGIDU000CR.Coil1023_Tank_Enable | `0`: Enable, `1`: Disable |
| — | FC 3 | `415` (`0x019F`) | `0x019F` | `uint16` / `w` | k=1, [0..300] | — | EVD_Emb_1.CompOff_ValveKeepTime_Setting | — |
| — | FC 3 | `416` (`0x01A0`) | `0x01A0` | `uint16` / `w` | k=1, [0..480] | — | EVD_Emb_1.CompOff_ValvePositStep_Setting | — |
| — | FC 3 | `513` (`0x0201`) | `0x0201` | `int16` / `w` | k=0.1, [50..90] | — | Overheat_Alrm_TempSetP | — |
| — | FC 3 | `514` (`0x0202`) | `0x0202` | `int16` / `w` | k=0.1, [5..30] | — | Overheat_Alrm_TempDiff | — |
| — | FC 3 | `524` (`0x020C`) | `0x020C` | `int16` / `w` | k=0.1, [0x0048..40] | ℃ | CNCGGIDU000CR.HR1009_FloorHeat_CoolSetP | — |
| — | FC 3 | `525` (`0x020D`) | `0x020D` | `int16` / `w` | k=0.1, [10..0x0049] | ℃ | CNCGGIDU000CR.HR1010_FloorHeat_HeatSetP | — |
| — | FC 3 | `526` (`0x020E`) | `0x020E` | `int16` / `w` | k=0.1, [0..999] | — | CNCGGIDU000CR.HR1011_FloorHeat_Kp | — |
| — | FC 3 | `527` (`0x020F`) | `0x020F` | `uint16` / `w` | k=1, [0..9999] | — | CNCGGIDU000CR.HR1012_FloorHeat_Ti | — |
| — | FC 3 | `528` (`0x0210`) | `0x0210` | `int16` / `w` | k=0.1, [0..100] | — | CNCGGIDU000CR.HR1013_FloorHeat_PrbAlrmVlvPos | — |
| — | FC 3 | `529` (`0x0211`) | `0x0211` | `int16` / `w` | k=0.1, [3..30] | — | CNCGGIDU000CR.HR1014_Solar_TempDiffSetP | — |
| — | FC 3 | `530` (`0x0212`) | `0x0212` | `int16` / `w` | k=0.1, [50..99] | — | CNCGGIDU000CR.HR1015_Solar_MaxTankTempSetP | — |
| — | FC 3 | `531` (`0x0213`) | `0x0213` | `uint16` / `w` | k=1, [0..23] | h | CNCGGIDU000CR.HR1018_Tank_StartHour_1 | — |
| — | FC 3 | `532` (`0x0214`) | `0x0214` | `uint16` / `w` | k=1, [0..59] | m | CNCGGIDU000CR.HR1019_Tank_StartMin_1 | — |
| — | FC 3 | `533` (`0x0215`) | `0x0215` | `uint16` / `w` | k=1, [0..23] | h | CNCGGIDU000CR.HR1020_Tank_EndHour_1 | — |
| — | FC 3 | `534` (`0x0216`) | `0x0216` | `uint16` / `w` | k=1, [0..59] | m | CNCGGIDU000CR.HR1021_Tank_EndMin_1 | — |
| — | FC 3 | `535` (`0x0217`) | `0x0217` | `uint16` / `w` | k=1, [0..23] | h | CNCGGIDU000CR.HR1022_Tank_StartHour_2 | — |
| — | FC 3 | `536` (`0x0218`) | `0x0218` | `uint16` / `w` | k=1, [0..59] | m | CNCGGIDU000CR.HR1023_Tank_StartMin_2 | — |
| — | FC 3 | `537` (`0x0219`) | `0x0219` | `uint16` / `w` | k=1, [0..23] | h | CNCGGIDU000CR.HR1024_Tank_EndHour_2 | — |
| — | FC 3 | `538` (`0x021A`) | `0x021A` | `uint16` / `w` | k=1, [0..59] | m | CNCGGIDU000CR.HR1025_Tank_EndMin_2 | — |
| — | FC 3 | `539` (`0x021B`) | `0x021B` | `uint16` / `w` | k=1, [0..23] | h | CNCGGIDU000CR.HR1026_Tank_StartHour_3 | — |
| — | FC 3 | `540` (`0x021C`) | `0x021C` | `uint16` / `w` | k=1, [0..59] | m | CNCGGIDU000CR.HR1027_Tank_StartMin_3 | — |
| — | FC 3 | `541` (`0x021D`) | `0x021D` | `uint16` / `w` | k=1, [0..23] | h | CNCGGIDU000CR.HR1028_Tank_EndHour_3 | — |
| — | FC 3 | `542` (`0x021E`) | `0x021E` | `uint16` / `w` | k=1, [0..59] | m | CNCGGIDU000CR.HR1029_Tank_EndMin_3 | — |
| — | FC 3 | `543` (`0x021F`) | `0x021F` | `int16` / `w` | k=0.1, [10..55] | ℃ | CNCGGIDU000CR.HR1030_Tank_TankTempSetP | — |
| — | FC 3 | `544` (`0x0220`) | `0x0220` | `int16` / `w` | k=0.1, [2..20] | — | CNCGGIDU000CR.HR1031_Tank_TempDiffSetP | — |
| — | FC 3 | `546` (`0x0222`) | `0x0222` | `int16` / `w` | k=0.1, [0..100] | — | CNCGGIDU000CR.HR1041_FloorHeat_VlvMinPwrReq | — |
| — | FC 3 | `486` (`0x01E6`) | `0x01E6` | `int16` / `w` | k=0.1, [-50..10] | — | Low amb.temp alarm setp. | — |
| — | FC 3 | `487` (`0x01E7`) | `0x01E7` | `int16` / `w` | k=0.1, [-50..10] | — | Low amb.temp alarm diff. | — |
| — | FC 3 | `348` (`0x015C`) | `0x015C` | `int16` / `w` | k=1 | — | Import model code | — |
| — | FC 1 | `59` (`0x003B`) | `1_0x003B` | `bool` / `w` | — | — | Confirm import parameters | `0`: N, `1`: Y |
| — | FC 1 | `86` (`0x0056`) | `1_0x0056` | `bool` / `w` | — | — | — | — |

<a id="strona-4"></a>

### Strona 4: Ustawienia fabryczne / EEV (`User Mode`) (90 parametrów)

| Status | FC | Adres | Nazwa techniczna | Typ / R/W | Skala / Zakres | Jedn. | Opis (PL / EN) | Wartości (menu) |
| :---: | :---: | :---: | :--- | :---: | :--- | :---: | :--- | :--- |
| — | FC 3 | `112` (`0x0070`) | `0x0070` | `int16` / `w` | k=0.1, [-99..99] | — | EVD SH Setp. | — |
| — | FC 3 | `113` (`0x0071`) | `0x0071` | `int16` / `w` | k=0.1, [-99..99] | — | EVI SH Setp. | — |
| — | FC 3 | `114` (`0x0072`) | `0x0072` | `uint16` / `w` | k=1, [0..100] | — | EVD Startup pos. | — |
| — | FC 3 | `115` (`0x0073`) | `0x0073` | `uint16` / `w` | k=1, [0..480] | — | Defrost end pos. | — |
| — | FC 3 | `116` (`0x0074`) | `0x0074` | `int16` / `w` | k=0.1, [0..999] | — | Comp. speed max | — |
| — | FC 3 | `117` (`0x0075`) | `0x0075` | `int16` / `w` | k=0.1, [-99..99] | — | EVD SH Setp. | — |
| — | FC 3 | `118` (`0x0076`) | `0x0076` | `int16` / `w` | k=0.1, [-99..99] | — | EVI SH Setp. | — |
| — | FC 3 | `119` (`0x0077`) | `0x0077` | `uint16` / `w` | k=1, [0..100] | — | EVD Startup pos. | — |
| — | FC 3 | `120` (`0x0078`) | `0x0078` | `uint16` / `w` | k=1, [0..480] | — | Defrost end pos. | — |
| — | FC 3 | `121` (`0x0079`) | `0x0079` | `int16` / `w` | k=0.1, [0..999] | — | Comp. speed max | — |
| — | FC 3 | `122` (`0x007A`) | `0x007A` | `int16` / `w` | k=0.1, [-99..99] | — | EVD SH Setp. | — |
| — | FC 3 | `123` (`0x007B`) | `0x007B` | `int16` / `w` | k=0.1, [-99..99] | — | EVI SH Setp. | — |
| — | FC 3 | `124` (`0x007C`) | `0x007C` | `uint16` / `w` | k=1, [0..100] | — | EVD Startup pos. | — |
| — | FC 3 | `125` (`0x007D`) | `0x007D` | `uint16` / `w` | k=1, [0..480] | — | Defrost end pos. | — |
| — | FC 3 | `126` (`0x007E`) | `0x007E` | `int16` / `w` | k=0.1, [0..999] | — | Comp. speed max | — |
| — | FC 3 | `127` (`0x007F`) | `0x007F` | `int16` / `w` | k=0.1, [-99..99] | — | EVD SH Setp. | — |
| — | FC 3 | `128` (`0x0080`) | `0x0080` | `int16` / `w` | k=0.1, [-99..99] | — | EVI SH Setp. | — |
| — | FC 3 | `129` (`0x0081`) | `0x0081` | `uint16` / `w` | k=1, [0..100] | — | EVD Startup pos. | — |
| — | FC 3 | `130` (`0x0082`) | `0x0082` | `uint16` / `w` | k=1, [0..480] | — | Defrost end pos. | — |
| — | FC 3 | `131` (`0x0083`) | `0x0083` | `int16` / `w` | k=0.1, [0..999] | — | Comp. speed max | — |
| — | FC 3 | `132` (`0x0084`) | `0x0084` | `int16` / `w` | k=0.1, [-99..99] | — | EVD SH Setp. | — |
| — | FC 3 | `133` (`0x0085`) | `0x0085` | `int16` / `w` | k=0.1, [-99..99] | — | EVI SH Setp. | — |
| — | FC 3 | `134` (`0x0086`) | `0x0086` | `uint16` / `w` | k=1, [0..100] | — | EVD Startup pos. | — |
| — | FC 3 | `135` (`0x0087`) | `0x0087` | `uint16` / `w` | k=1, [0..480] | — | Defrost end pos. | — |
| — | FC 3 | `136` (`0x0088`) | `0x0088` | `int16` / `w` | k=0.1, [0..999] | — | Comp. speed max | — |
| — | FC 3 | `137` (`0x0089`) | `0x0089` | `int16` / `w` | k=0.1, [-99..99] | — | EVD SH Setp. | — |
| — | FC 3 | `138` (`0x008A`) | `0x008A` | `int16` / `w` | k=0.1, [-99..99] | — | EVI SH Setp. | — |
| — | FC 3 | `139` (`0x008B`) | `0x008B` | `uint16` / `w` | k=1, [0..100] | — | EVD Startup pos. | — |
| — | FC 3 | `140` (`0x008C`) | `0x008C` | `uint16` / `w` | k=1, [0..480] | — | Defrost end pos. | — |
| — | FC 3 | `141` (`0x008D`) | `0x008D` | `int16` / `w` | k=0.1, [0..999] | — | Comp. speed max | — |
| — | FC 3 | `142` (`0x008E`) | `0x008E` | `int16` / `w` | k=0.1, [-99..99] | — | EVD SH Setp. | — |
| — | FC 3 | `143` (`0x008F`) | `0x008F` | `int16` / `w` | k=0.1, [-99..99] | — | EVI SH Setp. | — |
| — | FC 3 | `144` (`0x0090`) | `0x0090` | `uint16` / `w` | k=1, [0..100] | — | EVD Startup pos. | — |
| — | FC 3 | `145` (`0x0091`) | `0x0091` | `uint16` / `w` | k=1, [0..480] | — | Defrost end pos. | — |
| — | FC 3 | `146` (`0x0092`) | `0x0092` | `int16` / `w` | k=0.1, [0..999] | — | Comp. speed max | — |
| — | FC 3 | `147` (`0x0093`) | `0x0093` | `int16` / `w` | k=0.1, [-99..99] | — | EVD SH Setp. | — |
| — | FC 3 | `148` (`0x0094`) | `0x0094` | `int16` / `w` | k=0.1, [-99..99] | — | EVI SH Setp. | — |
| — | FC 3 | `149` (`0x0095`) | `0x0095` | `uint16` / `w` | k=1, [0..100] | — | EVD Startup pos. | — |
| — | FC 3 | `150` (`0x0096`) | `0x0096` | `uint16` / `w` | k=1, [0..480] | — | Defrost end pos. | — |
| — | FC 3 | `151` (`0x0097`) | `0x0097` | `int16` / `w` | k=0.1, [0..999] | — | Comp. speed max | — |
| — | FC 3 | `152` (`0x0098`) | `0x0098` | `int16` / `w` | k=0.1, [-99..99] | — | EVD SH Setp. | — |
| — | FC 3 | `153` (`0x0099`) | `0x0099` | `int16` / `w` | k=0.1, [-99..99] | — | EVI SH Setp. | — |
| — | FC 3 | `154` (`0x009A`) | `0x009A` | `uint16` / `w` | k=1, [0..100] | — | EVD Startup pos. | — |
| — | FC 3 | `155` (`0x009B`) | `0x009B` | `uint16` / `w` | k=1, [0..480] | — | Defrost end pos. | — |
| — | FC 3 | `156` (`0x009C`) | `0x009C` | `int16` / `w` | k=0.1, [0..999] | — | Comp. speed max | — |
| — | FC 3 | `157` (`0x009D`) | `0x009D` | `int16` / `w` | k=0.1, [-99..99] | — | EVD SH Setp. | — |
| — | FC 3 | `158` (`0x009E`) | `0x009E` | `int16` / `w` | k=0.1, [-99..99] | — | EVI SH Setp. | — |
| — | FC 3 | `159` (`0x009F`) | `0x009F` | `uint16` / `w` | k=1, [0..100] | — | EVD Startup pos. | — |
| — | FC 3 | `160` (`0x00A0`) | `0x00A0` | `uint16` / `w` | k=1, [0..480] | — | Defrost end pos. | — |
| — | FC 3 | `161` (`0x00A1`) | `0x00A1` | `int16` / `w` | k=0.1, [0..999] | — | Comp. speed max | — |
| — | FC 3 | `162` (`0x00A2`) | `0x00A2` | `int16` / `w` | k=0.1, [-99..99] | — | EVD SH Setp. | — |
| — | FC 3 | `163` (`0x00A3`) | `0x00A3` | `int16` / `w` | k=0.1, [-99..99] | — | EVI SH Setp. | — |
| — | FC 3 | `164` (`0x00A4`) | `0x00A4` | `uint16` / `w` | k=1, [0..100] | — | EVD Startup pos. | — |
| — | FC 3 | `165` (`0x00A5`) | `0x00A5` | `int16` / `w` | k=0.1, [0..999] | — | Comp. speed max | — |
| — | FC 3 | `166` (`0x00A6`) | `0x00A6` | `int16` / `w` | k=0.1, [-99..99] | — | EVD SH Setp. | — |
| — | FC 3 | `167` (`0x00A7`) | `0x00A7` | `int16` / `w` | k=0.1, [-99..99] | — | EVI SH Setp. | — |
| — | FC 3 | `168` (`0x00A8`) | `0x00A8` | `uint16` / `w` | k=1, [0..100] | — | EVD Startup pos. | — |
| — | FC 3 | `169` (`0x00A9`) | `0x00A9` | `int16` / `w` | k=0.1, [0..999] | — | Comp. speed max | — |
| — | FC 3 | `170` (`0x00AA`) | `0x00AA` | `int16` / `w` | k=0.1, [-99..99] | — | EVD SH Setp. | — |
| — | FC 3 | `171` (`0x00AB`) | `0x00AB` | `int16` / `w` | k=0.1, [-99..99] | — | EVI SH Setp. | — |
| — | FC 3 | `172` (`0x00AC`) | `0x00AC` | `uint16` / `w` | k=1, [0..100] | — | EVD Startup pos. | — |
| — | FC 3 | `173` (`0x00AD`) | `0x00AD` | `int16` / `w` | k=0.1, [0..999] | — | Comp. speed max | — |
| — | FC 3 | `174` (`0x00AE`) | `0x00AE` | `int16` / `w` | k=0.1, [-99..99] | — | EVD SH Setp. | — |
| — | FC 3 | `175` (`0x00AF`) | `0x00AF` | `int16` / `w` | k=0.1, [-99..99] | — | EVI SH Setp. | — |
| — | FC 3 | `176` (`0x00B0`) | `0x00B0` | `uint16` / `w` | k=1, [0..100] | — | EVD Startup pos. | — |
| — | FC 3 | `177` (`0x00B1`) | `0x00B1` | `int16` / `w` | k=0.1, [0..999] | — | Comp. speed max | — |
| — | FC 3 | `178` (`0x00B2`) | `0x00B2` | `int16` / `w` | k=0.1, [-99..99] | — | EVD SH Setp. | — |
| — | FC 3 | `179` (`0x00B3`) | `0x00B3` | `int16` / `w` | k=0.1, [-99..99] | — | EVI SH Setp. | — |
| — | FC 3 | `180` (`0x00B4`) | `0x00B4` | `uint16` / `w` | k=1, [0..100] | — | EVD Startup pos. | — |
| — | FC 3 | `181` (`0x00B5`) | `0x00B5` | `int16` / `w` | k=0.1, [0..999] | — | Comp. speed max | — |
| — | FC 3 | `393` (`0x0189`) | `0x0189` | `int16` / `w` | k=0.1, [-35..0] | ℃ | CoolHeatMng.AmbTempSetting[1] | — |
| — | FC 3 | `394` (`0x018A`) | `0x018A` | `int16` / `w` | k=0.1, [-35..0] | ℃ | CoolHeatMng.AmbTempSetting[2] | — |
| — | FC 3 | `395` (`0x018B`) | `0x018B` | `int16` / `w` | k=0.1, [-35..0] | ℃ | CoolHeatMng.AmbTempSetting[3] | — |
| — | FC 3 | `396` (`0x018C`) | `0x018C` | `int16` / `w` | k=0.1, [0..99] | — | CoolHeatMng.AmbTempDiffSetting | — |
| — | FC 3 | `397` (`0x018D`) | `0x018D` | `int16` / `w` | k=0.1, [0..0x0049] | — | CoolHeatMng.MaxSetpointSetting[2] | — |
| — | FC 3 | `398` (`0x018E`) | `0x018E` | `int16` / `w` | k=0.1, [0..0x0049] | — | CoolHeatMng.MaxSetpointSetting[3] | — |
| — | FC 3 | `399` (`0x018F`) | `0x018F` | `int16` / `w` | k=0.1, [0..0x0049] | — | CoolHeatMng.MaxSetpointSetting[4] | — |
| — | FC 3 | `496` (`0x01F0`) | `0x01F0` | `int16` / `w` | k=0.1, [25..60] | — | Comp.Min Speed Rps 1（-5.0℃<Amb<=-1.0℃） | — |
| — | FC 3 | `497` (`0x01F1`) | `0x01F1` | `int16` / `w` | k=0.1, [25..60] | — | Comp.Min Speed Rps 2（-10.0℃<Amb<=-6.0℃） | — |
| — | FC 3 | `498` (`0x01F2`) | `0x01F2` | `int16` / `w` | k=0.1, [25..60] | — | Comp.Min Speed Rps 3（-15.0℃<Amb<=-11.0℃） | — |
| — | FC 3 | `499` (`0x01F3`) | `0x01F3` | `int16` / `w` | k=0.1, [25..60] | — | Comp.Min Speed Rps 4（-20.0℃<Amb<=-16.0℃） | — |
| — | FC 3 | `500` (`0x01F4`) | `0x01F4` | `int16` / `w` | k=0.1, [25..60] | — | Comp.Min Speed Rps 5（Amb<=-21.0℃） | — |
| — | FC 3 | `501` (`0x01F5`) | `0x01F5` | `int16` / `w` | k=0.1, [0..99] | ℃ | Comp.speed max down temp 1（-5.0℃<Amb<=-1.0℃） | — |
| — | FC 3 | `502` (`0x01F6`) | `0x01F6` | `int16` / `w` | k=0.1, [0..99] | ℃ | Comp.speed max down temp  2（-10.0℃<Amb<=-6.0℃） | — |
| — | FC 3 | `503` (`0x01F7`) | `0x01F7` | `int16` / `w` | k=0.1, [0..99] | ℃ | Comp.speed max down temp 3（-15.0℃<Amb<=-11.0℃） | — |
| — | FC 3 | `504` (`0x01F8`) | `0x01F8` | `int16` / `w` | k=0.1, [0..99] | ℃ | Comp.speed max down temp 4（-20.0℃<Amb<=-16.0℃） | — |
| — | FC 3 | `505` (`0x01F9`) | `0x01F9` | `int16` / `w` | k=0.1, [0..99] | ℃ | Comp.speed max down temp 5（Amb<=-21.0℃） | — |
| — | FC 3 | `506` (`0x01FA`) | `0x01FA` | `int16` / `w` | k=0.1, [0.5..10] | ℃ | BLDC_Mng.Set_RpsDownTempDiff | — |
| — | FC 3 | `507` (`0x01FB`) | `0x01FB` | `int16` / `w` | k=0.1, [0..20] | — | BLDC_Mng.Set_MaxSpeedRpsDown | — |
| — | FC 3 | `567` (`0x0237`) | `0x0237` | `float` / `r` | k=1 | L/h | WaterFlowValue(new) | — |

<a id="strona-5"></a>

### Strona 5: Tryb ręczny (`Manual Control`) (24 parametrów)

| Status | FC | Adres | Nazwa techniczna | Typ / R/W | Skala / Zakres | Jedn. | Opis (PL / EN) | Wartości (menu) |
| :---: | :---: | :---: | :--- | :---: | :--- | :---: | :--- | :--- |
| — | FC 1 | `3` (`0x0003`) | `1_0x0003` | `bool` / `w` | — | — | Ręczne sterowanie pompy obieg. / *En. pump manual* | `0`: N, `1`: T |
| — | FC 3 | `23` (`0x0017`) | `0x0017` | `int16` / `w` | k=0.1, [0..100] | — | Odniesienie Prędkości / *Speed refer* | — |
| — | FC 1 | `4` (`0x0004`) | `1_0x0004` | `bool` / `w` | — | — | Prędkość Wentylatora / *Fan Speed req.* | `0`: N, `1`: T |
| — | FC 3 | `24` (`0x0018`) | `0x0018` | `int16` / `w` | k=0.1, [0..100] | — | Odniesienie Prędkości / *Speed refer* | — |
| — | FC 1 | `5` (`0x0005`) | `1_0x0005` | `bool` / `w` | — | — | Ręczne sterowanie sprężarką / *Compr. manual control Manual mode* | `0`: N, `1`: T |
| — | FC 3 | `25` (`0x0019`) | `0x0019` | `int16` / `w` | k=0.1, [0..100] | — | Odniesienie Prędkości / *Speed refer* | — |
| — | FC 1 | `6` (`0x0006`) | `1_0x0006` | `bool` / `w` | — | — | Ręczne pozycjonowanie EEV nr1 / *EEV n°1 Manual positioning* | `0`: N, `1`: T |
| — | FC 3 | `26` (`0x001A`) | `0x001A` | `uint16` / `w` | k=1, [0..480] | — | Pozycjonowanie / *Position* | — |
| — | FC 1 | `7` (`0x0007`) | `1_0x0007` | `bool` / `w` | — | — | Zawórór 4 Drogowy / *4 way valve* | `0`: N, `1`: T |
| — | FC 1 | `8` (`0x0008`) | `1_0x0008` | `bool` / `w` | — | — | Zawórór 3 Drogowy / *3 way valve* | `0`: N, `1`: T |
| — | FC 1 | `9` (`0x0009`) | `1_0x0009` | `bool` / `w` | — | — | Grzałka Sprężarki / *Crank heater* | `0`: N, `1`: T |
| — | FC 1 | `10` (`0x000A`) | `1_0x000A` | `bool` / `w` | — | — | Grzałka Obudowy / *Chassis heater* | `0`: N, `1`: T |
| — | FC 1 | `11` (`0x000B`) | `1_0x000B` | `bool` / `w` | — | — | Pompa Obiegowa / *Terminal pump* | `0`: N, `1`: T |
| — | FC 1 | `12` (`0x000C`) | `1_0x000C` | `bool` / `w` | — | — | Grzałka / *Heater* | `0`: N, `1`: T |
| — | FC 1 | `13` (`0x000D`) | `1_0x000D` | `bool` / `w` | — | — | Włącz Zasilanie / *Insert_POWER* | `0`: N, `1`: T |
| — | FC 1 | `45` (`0x002D`) | `1_0x002D` | `bool` / `w` | — | — | DI4: WE Chłodzenie / *DI4:Cool Switch* | `0`: NC, `1`: ON |
| — | FC 1 | `46` (`0x002E`) | `1_0x002E` | `bool` / `w` | — | — | DI6: WE Ogrzewanie / *DI6:Heat Switch* | `0`: NC, `1`: ON |
| — | FC 1 | `47` (`0x002F`) | `1_0x002F` | `bool` / `w` | — | — | Pumpa Obiegowa Auto / *Pump Auto* | `0`: Disable, `1`: Enable |
| — | FC 1 | `48` (`0x0030`) | `1_0x0030` | `bool` / `w` | — | — | Ręczne Ustaw. EEV2 / *EEV2Manual positioning* | `0`: Disable, `1`: Enable |
| — | FC 1 | `49` (`0x0031`) | `1_0x0031` | `bool` / `w` | — | — | Wysoka Prędkość Wentylatora / *Fan high speed* | `0`: Disable, `1`: Enable |
| — | FC 1 | `50` (`0x0032`) | `1_0x0032` | `bool` / `w` | — | — | Niska Prędkość Wentylatora / *Fan low speed* | `0`: Disable, `1`: Enable |
| — | FC 1 | `51` (`0x0033`) | `1_0x0033` | `bool` / `w` | — | — | Logika Wentylatora / *Fan Mode Bool* | `0`: Step, `1`: Level |
| — | FC 3 | `262` (`0x0106`) | `0x0106` | `uint16` / `w` | k=1, [0..480] | — | Pozycja EEV2 / *EEV2Position* | — |
| — | FC 1 | `57` (`0x0039`) | `1_0x0039` | `bool` / `w` | — | — | Restore default parameters | `0`: N, `1`: Y |

<a id="strona-6"></a>

### Strona 6: Odczyty i pomiary (`Query Parm`) (95 parametrów)

| Status | FC | Adres | Nazwa techniczna | Typ / R/W | Skala / Zakres | Jedn. | Opis (PL / EN) | Wartości (menu) |
| :---: | :---: | :---: | :--- | :---: | :--- | :---: | :--- | :--- |
| ✅ | FC 3 | `188` (`0x00BC`) | `back_water_temp` | `int16` / `r` | k=0.1 | — | B1:Temp.Powrotu / *B1: Inlet temp.* | — |
| ✅ | FC 3 | `189` (`0x00BD`) | `0x00BD` | `int16` / `r` | k=0.1 | — | B2:Temp.Zasilania / *B2: Outlet temp.* | — |
| ✅ | FC 3 | `190` (`0x00BE`) | `0x00BE` | `int16` / `r` | k=0.1 | — | B3:Temp.Zewnętrzna / *B3:Ext temp.* | — |
| ✅ | FC 3 | `191` (`0x00BF`) | `0x00BF` | `int16` / `r` | k=0.1 | — | B4:Temp. Czynn. Sprężanie / *B4:Disch. gas temp.* | — |
| ✅ | FC 3 | `192` (`0x00C0`) | `0x00C0` | `int16` / `r` | k=0.1 | — | B5:Temp.Czynn.Ssanie / *B5:Suct. gas temp.* | — |
| ✅ | FC 3 | `193` (`0x00C1`) | `0x00C1` | `int16` / `r` | k=0.1 | — | B6:Ciśnienie sprężania / *B6:Disch. press.* | — |
| ✅ | FC 3 | `194` (`0x00C2`) | `0x00C2` | `int16` / `r` | k=0.1 | — | B7:Ciśnienie Ssania / *B7:Suct. press.* | — |
| ✅ | FC 3 | `195` (`0x00C3`) | `0x00C3` | `int16` / `r` | k=0.1 | — | B8:Temp Zasobnika CWU / *B8:Hotwater temp.* | — |
| ✅ | FC 3 | `196` (`0x00C4`) | `0x00C4` | `int16` / `r` | k=0.1 | — | B9:Temp. Parownika / *B9:Coil temp.* | — |
| ✅ | FC 2 | `0` (`0x0000`) | `2_0x0000` | `bool` / `r` | — | — | Jednostka WŁ/WYŁ / *On/Off* | `0`: WYŁ., `1`: WŁ. |
| — | FC 2 | `1` (`0x0001`) | `2_0x0001` | `bool` / `r` | — | — | ID1: WE Przepływ / *ID1: Flow switch* | `0`: WŁ., `1`: WYŁ. |
| — | FC 2 | `2` (`0x0002`) | `2_0x0002` | `bool` / `r` | — | — | ID2: WE Połączenie / *ID2: Linkage switch* | `0`: WŁ., `1`: WYŁ. |
| — | FC 2 | `3` (`0x0003`) | `2_0x0003` | `bool` / `r` | — | — | ID3: WE A/C / *ID3: A/C Linkage switch* | `0`: WŁ., `1`: WYŁ. |
| — | FC 3 | `390` (`0x0186`) | `0x0186` | `uint16` / `r` | k=1 | — | BLDC_Mng.IRparam_PWRP1.IR113_DCBusVoltage | — |
| — | FC 2 | `5` (`0x0005`) | `2_0x0005` | `bool` / `r` | — | — | D01: WY Wysokie Obroty Wentylatora / *D01: Fan high speed* | `0`: N, `1`: T |
| ✅ | FC 2 | `6` (`0x0006`) | `2_0x0006` | `bool` / `r` | — | — | D02: WY Niskie Obroty Wentylatora / *D02: Fan low speed* | `0`: N, `1`: T |
| — | FC 2 | `7` (`0x0007`) | `2_0x0007` | `bool` / `r` | — | — | D03: WY Zawórór 4 drogowy / *D03: 4 way valve* | `0`: N, `1`: T |
| — | FC 2 | `8` (`0x0008`) | `2_0x0008` | `bool` / `r` | — | — | D04: WY Pompa Obiegowa / *D04: Pump* | `0`: N, `1`: T |
| — | FC 2 | `9` (`0x0009`) | `2_0x0009` | `bool` / `r` | — | — | D05: WY Grzałka Obudowy / *D05: Chassis heater* | `0`: N, `1`: T |
| ✅ | FC 2 | `10` (`0x000A`) | `2_0x000A` | `bool` / `r` | — | — | D06: WY Grzałka Sprężarki / *D06: Crank heater* | `0`: N, `1`: T |
| ✅ | FC 2 | `11` (`0x000B`) | `2_0x000B` | `bool` / `r` | — | — | D07: WY Zawórór 3 Drogowy / *D07: Three valve* | `0`: N, `1`: T |
| — | FC 2 | `12` (`0x000C`) | `2_0x000C` | `bool` / `r` | — | — | D09: Wy Grzałka / *D09: Heater* | `0`: N, `1`: T |
| ✅ | FC 3 | `197` (`0x00C5`) | `0x00C5` | `int16` / `r` | k=0.1 | — | Y1: WY Wentylatora / *Y1: Fan output* | — |
| ✅ | FC 3 | `198` (`0x00C6`) | `0x00C6` | `int16` / `r` | k=0.1 | — | Y3: WY Pompy Obieg / *Y3: Pump output* | — |
| ✅ | FC 3 | `199` (`0x00C7`) | `0x00C7` | `uint16` / `r` | k=1 | — | WY Wentylatora 1 / *DC Fan 1 Output* | — |
| ✅ | FC 3 | `200` (`0x00C8`) | `0x00C8` | `uint16` / `r` | k=1 | — | Obr. Wentyl.1 Pomiar / *DC Fan 1 Feedback* | — |
| ✅ | FC 3 | `201` (`0x00C9`) | `0x00C9` | `uint16` / `r` | k=1 | — | Wentylatora 2 / *DC Fan 2 Output* | — |
| ✅ | FC 3 | `202` (`0x00CA`) | `0x00CA` | `uint16` / `r` | k=1 | — | Obr Wentyl.2 Pomiar / *DC Fan 2 Feedback* | — |
| ✅ | FC 3 | `203` (`0x00CB`) | `0x00CB` | `int16` / `r` | k=0.1 | — | Wydajność Sprężarki - Wymagana / *Compr. capacity regul. Required cap.* | — |
| ✅ | FC 3 | `204` (`0x00CC`) | `0x00CC` | `int16` / `r` | k=0.1 | — | Aktualna Wydajność Sprężarki / *Actual cap.* | — |
| ✅ | FC 3 | `205` (`0x00CD`) | `0x00CD` | `int16` / `r` | k=0.1 | — | Aktualne Obr. Spręzarki / *Acutal speed* | — |
| ✅ | FC 3 | `206` (`0x00CE`) | `0x00CE` | `int16` / `r` | k=0.1 | — | Temp. Parownika / *Evaporator Temp.* | — |
| ✅ | FC 3 | `207` (`0x00CF`) | `0x00CF` | `uint16` / `r` | k=1 | — | Otwarcie EEV / *EEV opening* | — |
| ✅ | FC 3 | `208` (`0x00D0`) | `0x00D0` | `int16` / `r` | k=0.1 | — | Przegrzanie na Sprężaniu / *DscgSH* | — |
| — | FC 3 | `209` (`0x00D1`) | `0x00D1` | `enum` / `r` | k=0, [0..2] | — | Status | `0`: OK, `1`: Sterowany, `2`: ograniczony |
| — | FC 3 | `210` (`0x00D2`) | `0x00D2` | `enum` / `r` | k=0, [0..5] | — | Zabezpieczenie / *Protection* | `0`: Nie, `1`: Nie, `2`: Niskie, `3`: lop, `4`: Mop, `5`: Wysokie |
| — | FC 3 | `211` (`0x00D3`) | `0x00D3` | `int16` / `r` | k=0.1 | — | Przegrzanie na ssaniu / *Suction SH* | — |
| — | FC 3 | `215` (`0x00D7`) | `0x00D7` | `enum` / `r` | k=0, [0..3] | — | Wybor Trybu Pracy / *Work mode select* | `0`: Chłodzenie, `1`: Grzanie, `2`: CWU |
| — | FC 3 | `216` (`0x00D8`) | `env_temp` | `int16` / `r` | k=0.1 | — | Temperatura / *Temp.* | — |
| — | FC 3 | `217` (`0x00D9`) | `UnitStatus` | `uint16` / `r` | k=1 | — | Status | `0`: prepare, `1`: WŁ., `2`: AlarmWYŁ., `3`: NetWYŁ., `4`: MonitWYŁ., `5`: BezpieczWYŁ., `6`: KluczWYŁ., `7`: TrybRęczny, `8`: OchronaZamarzanie, `9`: SiećWł., `10`: KonvertWYŁ., `11`: Sterylizacja |
| — | FC 2 | `178` (`0x00B2`) | `2_0x00B2` | `bool` / `r` | — | — | Pompa Obiegowa / *Pump* | `0`: WYŁ., `1`: WŁ. |
| — | FC 2 | `179` (`0x00B3`) | `2_0x00B3` | `bool` / `r` | — | — | sprężarka / *Comp.* | `0`: WYŁ., `1`: WŁ. |
| — | FC 2 | `180` (`0x00B4`) | `2_0x00B4` | `bool` / `r` | — | — | Wentylator / *Fan* | `0`: WYŁ., `1`: WŁ. |
| — | FC 2 | `181` (`0x00B5`) | `2_0x00B5` | `bool` / `r` | — | — | ID4: WE Chlodzenie / *ID4: Cooling linkage* | `0`: ON, `1`: OFF |
| — | FC 2 | `182` (`0x00B6`) | `2_0x00B6` | `bool` / `r` | — | — | ID6: WE Ogrzewanie / *ID6: Heating linkage* | `0`: ON, `1`: OFF |
| — | FC 2 | `183` (`0x00B7`) | `2_0x00B7` | `bool` / `r` | — | — | D08: WY Terminal Pompy / *D08: Terminal Pump* | `0`: WYŁ., `1`: WŁ. |
| — | FC 2 | `184` (`0x00B8`) | `2_0x00B8` | `bool` / `r` | — | — | Limit DeltaTemp / *Enable DeltaTemp Limit* | `0`: WYŁ., `1`: WŁ. |
| — | FC 2 | `185` (`0x00B9`) | `2_0x00B9` | `bool` / `r` | — | — | Limit NiskaTempZasilania / *Enable LowOutletTemp Limit* | `0`: WYŁ., `1`: WŁ. |
| — | FC 2 | `186` (`0x00BA`) | `2_0x00BA` | `bool` / `r` | — | — | Limit WysokaTempZasilania / *Enable highOutletTemp Limit* | `0`: WYŁ., `1`: WŁ. |
| — | FC 3 | `309` (`0x0135`) | `0x0135` | `uint16` / `w` | k=1, [0..480] | — | Otwarcie EEV2 / *EEV2 opening* | — |
| ✅ | FC 3 | `333` (`0x014D`) | `0x014D` | `int16` / `w` | k=0.1 | KW | BLDC_Mng.Info_PWRP1.Info_MotPwr | — |
| ✅ | FC 3 | `334` (`0x014E`) | `0x014E` | `uint16` / `w` | k=1 | V | BLDC_Mng.Info_PWRP1.Info_MotV | — |
| ✅ | FC 3 | `335` (`0x014F`) | `0x014F` | `int16` / `w` | k=0.1 | A | BLDC_Mng.Info_PWRP1.Info_MotA | — |
| — | FC 2 | `4` (`0x0004`) | `2_0x0004` | `bool` / `r` | — | — | SG_Signal | `0`: Y, `1`: N |
| — | FC 3 | `355` (`0x0163`) | `0x0163` | `int16` / `r` | k=1 | — | SG_Mode | `0`: Normal, `1`: SG-, `2`: SG+, `3`: SG++ |
| — | FC 2 | `187` (`0x00BB`) | `2_0x00BB` | `bool` / `r` | — | — | EVU_Signal | `0`: Y, `1`: N |
| — | FC 3 | `376` (`0x0178`) | `EV` | `int16` / `r` | k=0.1 | V | InputsCheck.Meter_PhaseVoltage_A | — |
| — | FC 3 | `377` (`0x0179`) | `EVB` | `int16` / `r` | k=0.1 | V | InputsCheck.Meter_PhaseVoltage_B | — |
| — | FC 3 | `378` (`0x017A`) | `EVC` | `int16` / `r` | k=0.1 | V | InputsCheck.Meter_PhaseVoltage_C | — |
| — | FC 3 | `379` (`0x017B`) | `EA` | `int16` / `r` | k=0.1 | A | InputsCheck.Meter_PhaseCurrent_A | — |
| — | FC 3 | `380` (`0x017C`) | `EAB` | `int16` / `r` | k=0.1 | A | InputsCheck.Meter_PhaseCurrent_B | — |
| — | FC 3 | `381` (`0x017D`) | `EAC` | `int16` / `r` | k=0.1 | A | InputsCheck.Meter_PhaseCurrent_C | — |
| — | FC 3 | `382` (`0x017E`) | `EP` | `float` / `r` | k=0.001 | kW | InputsCheck.Meter_TotalActivePower | — |
| — | FC 3 | `384` (`0x0180`) | `e_quantity` | `float` / `r` | k=1 | kWh | InputsCheck.Meter_TotalActivePowerConsumption | — |
| — | FC 3 | `387` (`0x0183`) | `0x0183` | `float` / `r` | k=0.001 | kW | InputsCheck.UnitPower | — |
| — | FC 3 | `389` (`0x0185`) | `0x0185` | `int16` / `r` | k=0.1 | — | InputsCheck.Unit_COP | — |
| — | FC 3 | `372` (`0x0174`) | `0x0174` | `float` / `r` | k=1 | L/h | WaterFlowValue | — |
| — | FC 3 | `401` (`0x0191`) | `e_yesterday` | `float` / `r` | k=1 | kWh | InputsCheck.Record_PowerConsumption[1] | — |
| — | FC 3 | `403` (`0x0193`) | `e_2_yesterday` | `float` / `r` | k=1 | kWh | InputsCheck.Record_PowerConsumption[2] | — |
| — | FC 3 | `405` (`0x0195`) | `e_3_yesterday` | `float` / `r` | k=1 | kWh | InputsCheck.Record_PowerConsumption[3] | — |
| — | FC 3 | `407` (`0x0197`) | `e_4_yesterday` | `float` / `r` | k=1 | kWh | InputsCheck.Record_PowerConsumption[4] | — |
| — | FC 3 | `409` (`0x0199`) | `e_5_yesterday` | `float` / `r` | k=1 | kWh | InputsCheck.Record_PowerConsumption[5] | — |
| — | FC 3 | `411` (`0x019B`) | `e_6_yesterday` | `float` / `r` | k=1 | kWh | InputsCheck.Record_PowerConsumption[6] | — |
| — | FC 3 | `413` (`0x019D`) | `e_7_yesterday` | `float` / `r` | k=1 | kWh | InputsCheck.Record_PowerConsumption[7] | — |
| — | FC 2 | `203` (`0x00CB`) | `2_0x00CB` | `bool` / `r` | — | — | CNCGGIDU000CR.Coil1025_Output_WaterTankPump | `0`: WYŁ., `1`: WŁ. |
| — | FC 2 | `204` (`0x00CC`) | `2_0x00CC` | `bool` / `r` | — | — | CNCGGIDU000CR.Coil1026_Output_CoolHeatValve | `0`: WYŁ., `1`: WŁ. |
| — | FC 2 | `205` (`0x00CD`) | `2_0x00CD` | `bool` / `r` | — | — | CNCGGIDU000CR.Coil1027_Output_FloorHeatPump | `0`: WYŁ., `1`: WŁ. |
| — | FC 2 | `206` (`0x00CE`) | `2_0x00CE` | `bool` / `r` | — | — | CNCGGIDU000CR.Coil1028_Output_SolarPump | `0`: WYŁ., `1`: WŁ. |
| — | FC 2 | `207` (`0x00CF`) | `2_0x00CF` | `bool` / `r` | — | — | CNCGGIDU000CR.Coil1029_Output_Pump | `0`: WYŁ., `1`: WŁ. |
| — | FC 2 | `208` (`0x00D0`) | `2_0x00D0` | `bool` / `r` | — | — | CNCGGIDU000CR.Coil1030_Output_TerminalPump | `0`: WYŁ., `1`: WŁ. |
| — | FC 2 | `209` (`0x00D1`) | `2_0x00D1` | `bool` / `r` | — | — | CNCGGIDU000CR.Coil1031_Output_ThreeWayValve | `0`: WYŁ., `1`: WŁ. |
| — | FC 2 | `210` (`0x00D2`) | `2_0x00D2` | `bool` / `r` | — | — | CNCGGIDU000CR.Coil1032_Output_HeatingHeater | `0`: WYŁ., `1`: WŁ. |
| — | FC 2 | `211` (`0x00D3`) | `2_0x00D3` | `bool` / `r` | — | — | CNCGGIDU000CR.Coil1033_Output_HotwaterHeater | `0`: WYŁ., `1`: WŁ. |
| — | FC 3 | `364` (`0x016C`) | `0x016C` | `uint32` / `r` | k=1 | — | Working hours.Pump | — |
| — | FC 3 | `366` (`0x016E`) | `0x016E` | `uint32` / `r` | k=1 | — | Working hours.Comp | — |
| — | FC 3 | `368` (`0x0170`) | `0x0170` | `uint32` / `r` | k=1 | — | Working hours.Fan | — |
| — | FC 3 | `370` (`0x0172`) | `0x0172` | `uint32` / `r` | k=1 | — | Working hours.ThreeWVlv | — |
| — | FC 3 | `400` (`0x0190`) | `0x0190` | `int16` / `r` | k=0.1 | ℃ | CoolHeatMng.MaxSetpoint | — |
| ✅ | FC 3 | `488` (`0x01E8`) | `0x01E8` | `int16` / `r` | k=0.1 | — | Current Temp.step | — |
| — | FC 3 | `515` (`0x0203`) | `0x0203` | `int16` / `r` | k=0.1, [0..100] | ℃ | CNCGGIDU000CR.HR1000_VlvPosPercent | — |
| — | FC 3 | `516` (`0x0204`) | `0x0204` | `int16` / `r` | k=0.1, [0..100] | ℃ | CNCGGIDU000CR.HR1001_WaterTankPumpTemp | — |
| — | FC 3 | `517` (`0x0205`) | `0x0205` | `int16` / `r` | k=0.1, [0..100] | ℃ | CNCGGIDU000CR.HR1002_FloorHeatPumpTemp | — |
| — | FC 3 | `518` (`0x0206`) | `0x0206` | `int16` / `r` | k=0.1, [0..100] | ℃ | CNCGGIDU000CR.HR1003_WaterTankTemp | — |
| — | FC 3 | `519` (`0x0207`) | `0x0207` | `int16` / `r` | k=0.1, [0..100] | ℃ | CNCGGIDU000CR.HR1004_SolarPumpTemp | — |
| — | FC 3 | `545` (`0x0221`) | `0x0221` | `int16` / `r` | k=0.1, [0..100] | — | CNCGGIDU000CR.HR1032_Output_ValveOutput | — |

<a id="strona-7"></a>

### Strona 7: Zegar i harmonogramy (`TimeEdit`) (111 parametrów)

| Status | FC | Adres | Nazwa techniczna | Typ / R/W | Skala / Zakres | Jedn. | Opis (PL / EN) | Wartości (menu) |
| :---: | :---: | :---: | :--- | :---: | :--- | :---: | :--- | :--- |
| — | FC 3 | `593` (`0x0251`) | `0x0251` | `uint16` / `r` | k=1, m=2000 | Y | Current Time | — |
| — | FC 3 | `594` (`0x0252`) | `0x0252` | `uint16` / `r` | k=1 | M | Current Time | — |
| — | FC 3 | `595` (`0x0253`) | `0x0253` | `uint16` / `r` | k=1 | D | Current Time | — |
| — | FC 3 | `596` (`0x0254`) | `0x0254` | `uint16` / `r` | k=1 | H | Current Time | — |
| — | FC 3 | `597` (`0x0255`) | `0x0255` | `uint16` / `r` | k=1 | m | Current Time | — |
| — | FC 3 | `218` (`0x00DA`) | `0x00DA` | `uint16` / `w` | k=1, [0..23] | h | 1Pon.WŁ:godz. / *1Mon. ON: hour* | — |
| — | FC 3 | `219` (`0x00DB`) | `0x00DB` | `uint16` / `w` | k=1, [0..59] | m | 1Pon.WŁ:min. / *1Mon. ON: minute* | — |
| — | FC 3 | `232` (`0x00E8`) | `0x00E8` | `uint16` / `w` | k=1, [0..23] | h | 1Pon.Wył:godz. / *1Mon. OFF: hour* | — |
| — | FC 3 | `233` (`0x00E9`) | `0x00E9` | `uint16` / `w` | k=1, [0..59] | m | 1Pon.Wył:min. / *1Mon. OFF: minute* | — |
| — | FC 3 | `220` (`0x00DC`) | `0x00DC` | `uint16` / `w` | k=1, [0..23] | h | 1Wt.WŁ:godz. / *1Tue. ON: hour* | — |
| — | FC 3 | `221` (`0x00DD`) | `0x00DD` | `uint16` / `w` | k=1, [0..59] | m | 1Wt.WŁ:min. / *1Tue. ON: minute* | — |
| — | FC 3 | `234` (`0x00EA`) | `0x00EA` | `uint16` / `w` | k=1, [0..23] | h | 1Wt.Wył:godz. / *1Tue. OFF: hour* | — |
| — | FC 3 | `235` (`0x00EB`) | `0x00EB` | `uint16` / `w` | k=1, [0..59] | m | 1Wt.Wył:min. / *1Tue. OFF: minute* | — |
| — | FC 3 | `222` (`0x00DE`) | `0x00DE` | `uint16` / `w` | k=1, [0..23] | h | 1Śr.WŁ.godz. / *1Wed. ON: hour* | — |
| — | FC 3 | `223` (`0x00DF`) | `0x00DF` | `uint16` / `w` | k=1, [0..59] | m | 1Śr.WŁ.min. / *1Wed. ON: minute* | — |
| — | FC 3 | `236` (`0x00EC`) | `0x00EC` | `uint16` / `w` | k=1, [0..23] | h | 1Śr.Wył.godz. / *1Wed. OFF: hour* | — |
| — | FC 3 | `237` (`0x00ED`) | `0x00ED` | `uint16` / `w` | k=1, [0..59] | m | 1Śr.Wył.min. / *1Wed. OFF: minute* | — |
| — | FC 3 | `224` (`0x00E0`) | `0x00E0` | `uint16` / `w` | k=1, [0..23] | h | 1Czw.WŁ:godz / *1Thu. ON: hour* | — |
| — | FC 3 | `225` (`0x00E1`) | `0x00E1` | `uint16` / `w` | k=1, [0..59] | m | 1Czw.WŁ:min. / *1Thu. ON: minute* | — |
| — | FC 3 | `238` (`0x00EE`) | `0x00EE` | `uint16` / `w` | k=1, [0..23] | h | 1Czw.Wył:godz / *1Thu. OFF: hour* | — |
| — | FC 3 | `239` (`0x00EF`) | `0x00EF` | `uint16` / `w` | k=1, [0..59] | m | 1Czw.Wył:min. / *1Thu. OFF: minute* | — |
| — | FC 3 | `226` (`0x00E2`) | `0x00E2` | `uint16` / `w` | k=1, [0..23] | h | 1Piąt.WŁ:godz. / *1Fri. ON: hour* | — |
| — | FC 3 | `227` (`0x00E3`) | `0x00E3` | `uint16` / `w` | k=1, [0..59] | m | 1Piąt.WŁ:min. / *1Fri. ON: minute* | — |
| — | FC 3 | `240` (`0x00F0`) | `0x00F0` | `uint16` / `w` | k=1, [0..23] | h | 1Piąt.Wył:godz. / *1Fri. OFF: hour* | — |
| — | FC 3 | `241` (`0x00F1`) | `0x00F1` | `uint16` / `w` | k=1, [0..59] | m | 1Piąt.Wył:min. / *1Fri. OFF: minute* | — |
| — | FC 3 | `228` (`0x00E4`) | `0x00E4` | `uint16` / `w` | k=1, [0..23] | h | 1Sob.WŁ:godz / *1Sat. ON: hour* | — |
| — | FC 3 | `229` (`0x00E5`) | `0x00E5` | `uint16` / `w` | k=1, [0..59] | m | 1Sob.WŁ:min / *1Sat. ON: minute* | — |
| — | FC 3 | `242` (`0x00F2`) | `0x00F2` | `uint16` / `w` | k=1, [0..23] | h | 1Sob.Wył:godz / *1Sat. OFF: hour* | — |
| — | FC 3 | `243` (`0x00F3`) | `0x00F3` | `uint16` / `w` | k=1, [0..59] | m | 1Sob.Wył:min / *1Sat. OFF: minute* | — |
| — | FC 3 | `230` (`0x00E6`) | `0x00E6` | `uint16` / `w` | k=1, [0..23] | h | 1Nie.WŁ: godz / *1Sun. ON: hour* | — |
| — | FC 3 | `231` (`0x00E7`) | `0x00E7` | `uint16` / `w` | k=1, [0..59] | m | 1Nie.WŁ:min. / *1Sun. ON: minute* | — |
| — | FC 3 | `244` (`0x00F4`) | `0x00F4` | `uint16` / `w` | k=1, [0..23] | h | 1Nie.Wył: godz / *1Sun. OFF: hour* | — |
| — | FC 3 | `245` (`0x00F5`) | `0x00F5` | `uint16` / `w` | k=1, [0..59] | m | 1Nie.Wył:min. / *1Sun. OFF: minute* | — |
| — | FC 1 | `78` (`0x004E`) | `1_0x004E` | `bool` / `w` | — | — | TimezoneMng.En_Sch_Setp_Mon | `0`: Enable, `1`: Disable |
| — | FC 1 | `79` (`0x004F`) | `1_0x004F` | `bool` / `w` | — | — | TimezoneMng.En_Sch_Setp_Tue | `0`: Enable, `1`: Disable |
| — | FC 1 | `80` (`0x0050`) | `1_0x0050` | `bool` / `w` | — | — | TimezoneMng.En_Sch_Setp_Wed | `0`: Enable, `1`: Disable |
| — | FC 1 | `81` (`0x0051`) | `1_0x0051` | `bool` / `w` | — | — | TimezoneMng.En_Sch_Setp_Thu | `0`: Enable, `1`: Disable |
| — | FC 1 | `82` (`0x0052`) | `1_0x0052` | `bool` / `w` | — | — | TimezoneMng.En_Sch_Setp_Fri | `0`: Enable, `1`: Disable |
| — | FC 1 | `83` (`0x0053`) | `1_0x0053` | `bool` / `w` | — | — | TimezoneMng.En_Sch_Setp_Sat | `0`: Enable, `1`: Disable |
| — | FC 1 | `84` (`0x0054`) | `1_0x0054` | `bool` / `w` | — | — | TimezoneMng.En_Sch_Setp_Sun | `0`: Enable, `1`: Disable |
| — | FC 3 | `246` (`0x00F6`) | `0x00F6` | `uint16` / `w` | k=1, [0..23] | h | Godz. / *Hour* | — |
| — | FC 3 | `247` (`0x00F7`) | `0x00F7` | `uint16` / `w` | k=1, [0..59] | m | Min. / *Minute* | — |
| — | FC 3 | `248` (`0x00F8`) | `0x00F8` | `int16` / `w` | k=0.1, [-99..99] | — | Temp.Chłodzenia / *Cooling temp.* | — |
| — | FC 3 | `249` (`0x00F9`) | `0x00F9` | `int16` / `w` | k=0.1, [-99..99] | — | Temp.Ogrzewania / *Heating temp.* | — |
| — | FC 3 | `547` (`0x0223`) | `0x0223` | `int16` / `w` | k=0.1, [-99..99] | ℃ | W_TankSet_Temp | — |
| — | FC 3 | `561` (`0x0231`) | `0x0231` | `int16` / `w` | k=0.1, [0..100] | % | MaxSpeedRpsPercentSetting | — |
| — | FC 3 | `250` (`0x00FA`) | `0x00FA` | `uint16` / `w` | k=1, [0..23] | h | Godz. / *Hour* | — |
| — | FC 3 | `251` (`0x00FB`) | `0x00FB` | `uint16` / `w` | k=1, [0..59] | m | Min. / *Minute* | — |
| — | FC 3 | `252` (`0x00FC`) | `0x00FC` | `int16` / `w` | k=0.1, [-99..99] | — | Temp.Chłodzenia / *Cooling temp.* | — |
| — | FC 3 | `253` (`0x00FD`) | `0x00FD` | `int16` / `w` | k=0.1, [-99..99] | — | Temp.Ogrzewania / *Heating temp.* | — |
| — | FC 3 | `548` (`0x0224`) | `0x0224` | `int16` / `w` | k=0.1, [-99..99] | ℃ | W_TankSet_Temp | — |
| — | FC 3 | `562` (`0x0232`) | `0x0232` | `int16` / `w` | k=0.1, [0..100] | % | MaxSpeedRpsPercentSetting | — |
| — | FC 3 | `254` (`0x00FE`) | `0x00FE` | `uint16` / `w` | k=1, [0..23] | h | Godz. / *Hour* | — |
| — | FC 3 | `255` (`0x00FF`) | `0x00FF` | `uint16` / `w` | k=1, [0..59] | m | Min. / *Minute* | — |
| — | FC 3 | `256` (`0x0100`) | `0x0100` | `int16` / `w` | k=0.1, [-99..99] | — | Temp.Chłodzenia / *Cooling temp.* | — |
| — | FC 3 | `257` (`0x0101`) | `0x0101` | `int16` / `w` | k=0.1, [-99..99] | — | Temp.Ogrzewania / *Heating temp.* | — |
| — | FC 3 | `549` (`0x0225`) | `0x0225` | `int16` / `w` | k=0.1, [-99..99] | ℃ | W_TankSet_Temp | — |
| — | FC 3 | `563` (`0x0233`) | `0x0233` | `int16` / `w` | k=0.1, [0..100] | % | MaxSpeedRpsPercentSetting | — |
| — | FC 3 | `258` (`0x0102`) | `0x0102` | `uint16` / `w` | k=1, [0..23] | h | Godz. / *Hour* | — |
| — | FC 3 | `259` (`0x0103`) | `0x0103` | `uint16` / `w` | k=1, [0..59] | m | Min. / *Minute* | — |
| — | FC 3 | `260` (`0x0104`) | `0x0104` | `int16` / `w` | k=0.1, [-99..99] | — | Temp.Chłodzenia / *Cooling temp.* | — |
| — | FC 3 | `261` (`0x0105`) | `0x0105` | `int16` / `w` | k=0.1, [-99..99] | — | Temp.Ogrzewania / *Heating temp.* | — |
| — | FC 3 | `550` (`0x0226`) | `0x0226` | `int16` / `w` | k=0.1, [-99..99] | ℃ | W_TankSet_Temp | — |
| — | FC 3 | `564` (`0x0234`) | `0x0234` | `int16` / `w` | k=0.1, [0..100] | % | MaxSpeedRpsPercentSetting | — |
| — | FC 3 | `551` (`0x0227`) | `0x0227` | `uint16` / `w` | k=1, [0..23] | h | TempHr | — |
| — | FC 3 | `552` (`0x0228`) | `0x0228` | `uint16` / `w` | k=1, [0..59] | m | TempMin | — |
| — | FC 3 | `553` (`0x0229`) | `0x0229` | `int16` / `w` | k=0.1, [-99..99] | ℃ | S_Set_Temp | — |
| — | FC 3 | `554` (`0x022A`) | `0x022A` | `int16` / `w` | k=0.1, [-99..99] | ℃ | W_Set_Temp | — |
| — | FC 3 | `555` (`0x022B`) | `0x022B` | `int16` / `w` | k=0.1, [-99..99] | ℃ | W_TankSet_Temp | — |
| — | FC 3 | `565` (`0x0235`) | `0x0235` | `int16` / `w` | k=0.1, [0..100] | % | MaxSpeedRpsPercentSetting | — |
| — | FC 3 | `556` (`0x022C`) | `0x022C` | `uint16` / `w` | k=1, [0..23] | h | TempHr | — |
| — | FC 3 | `557` (`0x022D`) | `0x022D` | `uint16` / `w` | k=1, [0..59] | m | TempMin | — |
| — | FC 3 | `558` (`0x022E`) | `0x022E` | `int16` / `w` | k=0.1, [-99..99] | ℃ | S_Set_Temp | — |
| — | FC 3 | `559` (`0x022F`) | `0x022F` | `int16` / `w` | k=0.1, [-99..99] | ℃ | W_Set_Temp | — |
| — | FC 3 | `560` (`0x0230`) | `0x0230` | `int16` / `w` | k=0.1, [-99..99] | ℃ | W_TankSet_Temp | — |
| — | FC 3 | `566` (`0x0236`) | `0x0236` | `int16` / `w` | k=0.1, [0..100] | % | MaxSpeedRpsPercentSetting | — |
| — | FC 3 | `432` (`0x01B0`) | `0x01B0` | `uint16` / `w` | k=1, [0..23] | h | 2Pon.WŁ:godz. / *2Mon. ON: hour* | — |
| — | FC 3 | `433` (`0x01B1`) | `0x01B1` | `uint16` / `w` | k=1, [0..59] | m | 2Pon.WŁ:min. / *2Mon. ON: minute* | — |
| — | FC 3 | `446` (`0x01BE`) | `0x01BE` | `uint16` / `w` | k=1, [0..23] | h | 2Pon.Wył:godz. / *2Mon. OFF: hour* | — |
| — | FC 3 | `447` (`0x01BF`) | `0x01BF` | `uint16` / `w` | k=1, [0..59] | m | 2Pon.Wył:min. / *2Mon. OFF: minute* | — |
| — | FC 3 | `434` (`0x01B2`) | `0x01B2` | `uint16` / `w` | k=1, [0..23] | h | 2Wt.WŁ:godz. / *2Tue. ON: hour* | — |
| — | FC 3 | `435` (`0x01B3`) | `0x01B3` | `uint16` / `w` | k=1, [0..59] | m | 2Wt.WŁ:min. / *2Tue. ON: minute* | — |
| — | FC 3 | `448` (`0x01C0`) | `0x01C0` | `uint16` / `w` | k=1, [0..23] | h | 2Wt.Wył:godz. / *2Tue. OFF: hour* | — |
| — | FC 3 | `449` (`0x01C1`) | `0x01C1` | `uint16` / `w` | k=1, [0..59] | m | 2Wt.Wył:min. / *2Tue. OFF: minute* | — |
| — | FC 3 | `436` (`0x01B4`) | `0x01B4` | `uint16` / `w` | k=1, [0..23] | h | 2Śr.WŁ.godz. / *2Wed. ON: hour* | — |
| — | FC 3 | `437` (`0x01B5`) | `0x01B5` | `uint16` / `w` | k=1, [0..59] | m | 2Śr.WŁ.min. / *2Wed. ON: minute* | — |
| — | FC 3 | `450` (`0x01C2`) | `0x01C2` | `uint16` / `w` | k=1, [0..23] | h | 2Śr.Wył.godz. / *2Wed. OFF: hour* | — |
| — | FC 3 | `451` (`0x01C3`) | `0x01C3` | `uint16` / `w` | k=1, [0..59] | m | 2Śr.Wył.min. / *2Wed. OFF: minute* | — |
| — | FC 3 | `438` (`0x01B6`) | `0x01B6` | `uint16` / `w` | k=1, [0..23] | h | 2Czw.WŁ:godz / *2Thu. ON: hour* | — |
| — | FC 3 | `439` (`0x01B7`) | `0x01B7` | `uint16` / `w` | k=1, [0..59] | m | 2Czw.WŁ:min. / *2Thu. ON: minute* | — |
| — | FC 3 | `452` (`0x01C4`) | `0x01C4` | `uint16` / `w` | k=1, [0..23] | h | 2Czw.Wył:godz / *2Thu. OFF: hour* | — |
| — | FC 3 | `453` (`0x01C5`) | `0x01C5` | `uint16` / `w` | k=1, [0..59] | m | 2Czw.Wył:min. / *2Thu. OFF: minute* | — |
| — | FC 3 | `440` (`0x01B8`) | `0x01B8` | `uint16` / `w` | k=1, [0..23] | h | 2Piąt.WŁ:godz. / *2Fri. ON: hour* | — |
| — | FC 3 | `441` (`0x01B9`) | `0x01B9` | `uint16` / `w` | k=1, [0..59] | m | 2Piąt.WŁ:min. / *2Fri. ON: minute* | — |
| — | FC 3 | `454` (`0x01C6`) | `0x01C6` | `uint16` / `w` | k=1, [0..23] | h | 2Piąt.Wył:godz. / *2Fri. OFF: hour* | — |
| — | FC 3 | `455` (`0x01C7`) | `0x01C7` | `uint16` / `w` | k=1, [0..59] | m | 2Piąt.Wył:min. / *2Fri. OFF: minute* | — |
| — | FC 3 | `442` (`0x01BA`) | `0x01BA` | `uint16` / `w` | k=1, [0..23] | h | 2Sob.WŁ:godz / *2Sat. ON: hour* | — |
| — | FC 3 | `443` (`0x01BB`) | `0x01BB` | `uint16` / `w` | k=1, [0..59] | m | 2Sob.WŁ:min / *2Sat. ON: minute* | — |
| — | FC 3 | `456` (`0x01C8`) | `0x01C8` | `uint16` / `w` | k=1, [0..23] | h | 2Sob.Wył:godz / *2Sat. OFF: hour* | — |
| — | FC 3 | `457` (`0x01C9`) | `0x01C9` | `uint16` / `w` | k=1, [0..59] | m | 2Sob.Wył:min / *2Sat. OFF: minute* | — |
| — | FC 3 | `444` (`0x01BC`) | `0x01BC` | `uint16` / `w` | k=1, [0..23] | h | 2Nie.WŁ: godz / *2Sun. ON: hour* | — |
| — | FC 3 | `445` (`0x01BD`) | `0x01BD` | `uint16` / `w` | k=1, [0..59] | m | 2Nie.WŁ:min. / *2Sun. ON: minute* | — |
| — | FC 3 | `458` (`0x01CA`) | `0x01CA` | `uint16` / `w` | k=1, [0..23] | h | 2Nie.Wył: godz / *2Sun. OFF: hour* | — |
| — | FC 3 | `459` (`0x01CB`) | `0x01CB` | `uint16` / `w` | k=1, [0..59] | m | 2Nie.Wył:min. / *2Sun. OFF: minute* | — |
| — | FC 1 | `43` (`0x002B`) | `En_Date` | `bool` / `w` | — | — | Data / *Enable Date* | `0`: Disable, `1`: Enable |
| — | FC 3 | `182` (`0x00B6`) | `0x00B6` | `uint16` / `w` | k=1, [0..99] | YY | Rok / *Year* | — |
| — | FC 3 | `183` (`0x00B7`) | `0x00B7` | `uint16` / `w` | k=1, [0..12] | MM | Miesiąc / *Month* | — |
| — | FC 3 | `184` (`0x00B8`) | `0x00B8` | `uint16` / `w` | k=1, [0..31] | DD | Dzień / *Day* | — |
| — | FC 3 | `185` (`0x00B9`) | `0x00B9` | `uint16` / `w` | k=1, [0..23] | H | Godzina / *Hour* | — |
| — | FC 3 | `186` (`0x00BA`) | `0x00BA` | `uint16` / `w` | k=1, [0..59] | m | Minuty / *Minute* | — |
| — | FC 3 | `187` (`0x00BB`) | `0x00BB` | `uint16` / `w` | k=1, [1..7] | — | Dzien Tygodnia / *Day of Week* | `0`: NA, `1`: Poniedziałek, `2`: Wtorek, `3`: Środa, `4`: Czwartek, `5`: Piątek, `6`: Sobota, `7`: Niedziela |

<a id="strona-8"></a>

### Strona 8: Sprężarka BLDC (`BLDC Compressor` — `ignore: true`) (7 parametrów)

| Status | FC | Adres | Nazwa techniczna | Typ / R/W | Skala / Zakres | Jedn. | Opis (PL / EN) | Wartości (menu) |
| :---: | :---: | :---: | :--- | :---: | :--- | :---: | :--- | :--- |
| — | FC 3 | `16` (`0x0010`) | `0x0010` | `uint16` / `w` | k=1, [0..999] | — | Opóźniony start / *Start  delay* | — |
| — | FC 3 | `17` (`0x0011`) | `0x0011` | `uint16` / `w` | k=1, [0..999] | — | Opóźniony bieg / *Run Delay* | — |
| — | FC 3 | `18` (`0x0012`) | `0x0012` | `int16` / `w` | k=0.1, [20..120] | — | Wymuszona Prędkość startowa / *Start-up forced speed* | — |
| — | FC 3 | `19` (`0x0013`) | `0x0013` | `int16` / `w` | k=0.1, [0..999] | — | Prędkość maksymalna / *Max speed* | — |
| — | FC 3 | `20` (`0x0014`) | `0x0014` | `int16` / `w` | k=0.1, [0..99] | — | Prędkość minimalna / *Min speed* | — |
| — | FC 3 | `21` (`0x0015`) | `0x0015` | `uint16` / `w` | k=1, [0..32000] | — | Opóźnienie alarmu koperty / *Out of envelope alarm timeout* | — |
| — | FC 3 | `22` (`0x0016`) | `0x0016` | `uint16` / `w` | k=1, [0..32000] | — | Opóźn. alarmu nisk. ciśnienia / *Low pressure diff alarm timeout* | — |

<a id="strona-9"></a>

### Strona 9: Zawór EEV (`EVO OnBoard` — `ignore: true`) (13 parametrów)

| Status | FC | Adres | Nazwa techniczna | Typ / R/W | Skala / Zakres | Jedn. | Opis (PL / EN) | Wartości (menu) |
| :---: | :---: | :---: | :--- | :---: | :--- | :---: | :--- | :--- |
| — | FC 3 | `99` (`0x0063`) | `0x0063` | `int16` / `w` | k=0.1, [0..999] | — | MOP Prog / *Threshold* | — |
| — | FC 3 | `100` (`0x0064`) | `0x0064` | `int16` / `w` | k=0.1, [0..999] | — | MOP Ti / *Integral time* | — |
| — | FC 3 | `101` (`0x0065`) | `0x0065` | `uint16` / `w` | k=1, [0..999] | — | MOP Opóźniony Alarmu / *Alarm delay* | — |
| — | FC 3 | `102` (`0x0066`) | `0x0066` | `int16` / `w` | k=0.1, [0..999] | — | PID Kp / *Prop.gain* | — |
| — | FC 3 | `103` (`0x0067`) | `0x0067` | `int16` / `w` | k=0.1, [0..3200] | — | PID Ti / *Integr time* | — |
| — | FC 3 | `104` (`0x0068`) | `0x0068` | `int16` / `w` | k=0.1, [0..999] | — | PID Td / *Deriv time* | — |
| — | FC 3 | `105` (`0x0069`) | `0x0069` | `uint16` / `w` | k=1, [0..480] | — | Min Krok / *Min steps* | — |
| — | FC 3 | `106` (`0x006A`) | `0x006A` | `int16` / `w` | k=0.1, [0..999] | — | PID Kp / *Prop.gain* | — |
| — | FC 3 | `107` (`0x006B`) | `0x006B` | `int16` / `w` | k=0.1, [0..3200] | — | PID Ti / *Integr time* | — |
| — | FC 3 | `108` (`0x006C`) | `0x006C` | `int16` / `w` | k=0.1, [0..999] | — | PID Td / *Deriv time* | — |
| — | FC 3 | `109` (`0x006D`) | `0x006D` | `int16` / `w` | k=0.1, [0..999] | — | WysTemp Prog / *Threshold* | — |
| — | FC 3 | `110` (`0x006E`) | `0x006E` | `int16` / `w` | k=0.1, [0..999] | — | Wys Temp Ti / *Integral time* | — |
| — | FC 3 | `111` (`0x006F`) | `0x006F` | `uint16` / `w` | k=1, [0..65535] | — | Wys Temp Opóźniony Alarm / *Alarm delay* | — |

<a id="strona-10"></a>

### Strona 10: Alarmy i błędy (`Error Info`) (177 parametrów)

| Status | FC | Adres | Nazwa techniczna | Typ / R/W | Skala / Zakres | Jedn. | Opis (PL / EN) | Wartości (menu) |
| :---: | :---: | :---: | :--- | :---: | :--- | :---: | :--- | :--- |
| — | FC 1 | `41` (`0x0029`) | `AlrmResByBms` | `bool` / `w` | — | — | Reset Alarmu / *Alarm reset* | `0`: NWŁ.E, `1`: RESET |
| — | FC 2 | `13` (`0x000D`) | `2_0x000D` | `bool` / `r` | — | — | AL001 Pamięć alarmu zapełniona / *AL001 Too many mem writings* | `0`: OK, `1`: BŁĄD |
| — | FC 2 | `14` (`0x000E`) | `2_0x000E` | `bool` / `r` | — | — | AL002 Błąd zapisu pamięci / *AL002 Retain mem write error* | `0`: OK, `1`: BŁĄD |
| — | FC 2 | `15` (`0x000F`) | `2_0x000F` | `bool` / `r` | — | — | AL003 Czujnik Temp. Powrotu / *AL003 Inlet probe error* | `0`: OK, `1`: BŁĄD |
| — | FC 2 | `16` (`0x0010`) | `2_0x0010` | `bool` / `r` | — | — | AL004 Czujnik Temp. Zasilania / *AL004 Outlet probe error* | `0`: OK, `1`: BŁĄD |
| — | FC 2 | `17` (`0x0011`) | `2_0x0011` | `bool` / `r` | — | — | AL005 Czujnik Temp. Zewnętrznej / *AL005 Ambient probe error* | `0`: OK, `1`: BŁĄD |
| — | FC 2 | `18` (`0x0012`) | `2_0x0012` | `bool` / `r` | — | — | AL006 Temperatura skraplacza / *AL006 Condenser coil temp* | `0`: OK, `1`: BŁĄD |
| — | FC 2 | `19` (`0x0013`) | `2_0x0013` | `bool` / `r` | — | — | AL007 Czujnik Przepływu wody / *AL007 Water flow switch* | `0`: OK, `1`: BŁĄD |
| — | FC 2 | `20` (`0x0014`) | `2_0x0014` | `bool` / `r` | — | — | AL008 Alarm czujnika faz / *AL008 Phase sequ.prot.alarm* | `0`: OK, `1`: BŁĄD |
| — | FC 2 | `21` (`0x0015`) | `2_0x0015` | `bool` / `r` | — | — | AL009 Ostrzeżenie Godziny Pracy / *AL009 Unit work hour warning* | `0`: OK, `1`: BŁĄD |
| — | FC 2 | `22` (`0x0016`) | `2_0x0016` | `bool` / `r` | — | — | AL010 Ostrzeżenie Godziny Pracy Pompy Obiegowej / *AL010 Pump work hour warning* | `0`: OK, `1`: BŁĄD |
| — | FC 2 | `23` (`0x0017`) | `2_0x0017` | `bool` / `r` | — | — | AL011 Ostrzeżenie Godziny Pracy Sprężarki / *AL011 Comp.work hour warning* | `0`: OK, `1`: BŁĄD |
| — | FC 2 | `24` (`0x0018`) | `2_0x0018` | `bool` / `r` | — | — | AL012 Ostrzeżenie Godziny Pracy Wentylatora / *AL012 Cond.fan work hourWarn* | `0`: OK, `1`: BŁĄD |
| — | FC 2 | `25` (`0x0019`) | `2_0x0019` | `bool` / `r` | — | — | AL013 Niskie przegrz. - Zawór.A / *AL013 Low superheat - Vlv.A* | `0`: OK, `1`: BŁĄD |
| — | FC 2 | `26` (`0x001A`) | `2_0x001A` | `bool` / `r` | — | — | AL014 Niskie przegrz. - Zawór.B / *AL014 Low superheat - Vlv.B* | `0`: OK, `1`: BŁĄD |
| — | FC 2 | `27` (`0x001B`) | `2_0x001B` | `bool` / `r` | — | — | AL015 LOP - Vlv.A | `0`: OK, `1`: BŁĄD |
| — | FC 2 | `28` (`0x001C`) | `2_0x001C` | `bool` / `r` | — | — | AL016 LOP - Vlv.B | `0`: OK, `1`: BŁĄD |
| — | FC 2 | `29` (`0x001D`) | `2_0x001D` | `bool` / `r` | — | — | AL017 MOP - Vlv.A | `0`: OK, `1`: BŁĄD |
| — | FC 2 | `30` (`0x001E`) | `2_0x001E` | `bool` / `r` | — | — | AL018 MOP - Vlv.B | `0`: OK, `1`: BŁĄD |
| — | FC 2 | `31` (`0x001F`) | `2_0x001F` | `bool` / `r` | — | — | AL019 Błąd napęd. Zawór.A / *AL019 Motor error - Vlv.A* | `0`: OK, `1`: BŁĄD |
| — | FC 2 | `32` (`0x0020`) | `2_0x0020` | `bool` / `r` | — | — | AL020 Błąd napęd. Zawór.B / *AL020 Motor error - Vlv.B* | `0`: OK, `1`: BŁĄD |
| — | FC 2 | `33` (`0x0021`) | `2_0x0021` | `bool` / `r` | — | — | AL021 Niska temp. ssan. Zawór.A / *AL021 Low suct.temp. - Vlv.A* | `0`: OK, `1`: BŁĄD |
| — | FC 2 | `34` (`0x0022`) | `2_0x0022` | `bool` / `r` | — | — | AL022 Niska temp.ssan. Zawór.B / *AL022 Low suct.temp. - Vlv.B* | `0`: OK, `1`: BŁĄD |
| — | FC 2 | `35` (`0x0023`) | `2_0x0023` | `bool` / `r` | — | — | AL023 Wys.Temp Skrapl / *AL023 High condens.temp.EVD* | `0`: OK, `1`: BŁĄD |
| — | FC 2 | `36` (`0x0024`) | `2_0x0024` | `bool` / `r` | — | — | AL024 Błąd sondy S1 / *AL024 Probe S1 error EVD* | `0`: OK, `1`: BŁĄD |
| — | FC 2 | `37` (`0x0025`) | `2_0x0025` | `bool` / `r` | — | — | AL025 Błąd sondy S2 / *AL025 Probe S2 error EVD* | `0`: OK, `1`: BŁĄD |
| — | FC 2 | `38` (`0x0026`) | `2_0x0026` | `bool` / `r` | — | — | AL026 Błąd sondy S3 / *AL026 Probe S3 error EVD* | `0`: OK, `1`: BŁĄD |
| — | FC 2 | `39` (`0x0027`) | `2_0x0027` | `bool` / `r` | — | — | AL027 Błąd sondy S4 / *AL027 Probe S4 error EVD* | `0`: OK, `1`: BŁĄD |
| — | FC 2 | `40` (`0x0028`) | `2_0x0028` | `bool` / `r` | — | — | AL028 Rozładowanie Akumulatora / *AL028 Battery discharge EVD* | `0`: OK, `1`: BŁĄD |
| — | FC 2 | `41` (`0x0029`) | `2_0x0029` | `bool` / `r` | — | — | AL029 EEPROM Alarm / *AL029 EEPROM alarm EVD* | `0`: OK, `1`: BŁĄD |
| — | FC 2 | `42` (`0x002A`) | `2_0x002A` | `bool` / `r` | — | — | AL030 Niepełne zamknięcie EVD / *AL030 Incomplete closing EVD* | `0`: OK, `1`: BŁĄD |
| — | FC 2 | `43` (`0x002B`) | `2_0x002B` | `bool` / `r` | — | — | AL031 Awaryjne zamknięcie EVD / *AL031 Emergency closing EVD* | `0`: OK, `1`: BŁĄD |
| — | FC 2 | `44` (`0x002C`) | `2_0x002C` | `bool` / `r` | — | — | AL032 FW niekompatybilne EVD / *AL032 FW not compatible EVD* | `0`: OK, `1`: BŁĄD |
| — | FC 2 | `45` (`0x002D`) | `2_0x002D` | `bool` / `r` | — | — | AL033 Błąd konfiguracji EVD / *AL033 Config. error EVD* | `0`: OK, `1`: BŁĄD |
| — | FC 2 | `46` (`0x002E`) | `2_0x002E` | `bool` / `r` | — | — | AL034 EVD Napęd offline / *AL034 EVD Driver offline* | `0`: OK, `1`: BŁĄD |
| — | FC 2 | `47` (`0x002F`) | `2_0x002F` | `bool` / `r` | — | — | AL035 BLDC-alarm:Za wys. Rozn.Cisn. / *AL035 BLDC-alarm:High startup DeltaP* | `0`: OK, `1`: BŁĄD |
| — | FC 2 | `48` (`0x0030`) | `2_0x0030` | `bool` / `r` | — | — | AL036 BLDC-alarm:Wył sprężarka / *AL036 BLDC-alarm:Compressor shut off* | `0`: OK, `1`: BŁĄD |
| — | FC 2 | `49` (`0x0031`) | `2_0x0031` | `bool` / `r` | — | — | AL037 BLCD Alarm: Błąd transmisji / *AL037 BLDC-alarm:Out of Envelope* | `0`: OK, `1`: BŁĄD |
| — | FC 2 | `50` (`0x0032`) | `2_0x0032` | `bool` / `r` | — | — | AL038 BLCD Alarm: Nieudane uruchomienie / *AL038 BLDC-alarm:Starting fail wait* | `0`: OK, `1`: BŁĄD |
| — | FC 2 | `51` (`0x0033`) | `2_0x0033` | `bool` / `r` | — | — | AL039 BLCD Alarm: Błąd uruchamiania / *AL039 BLDC-alarm:Starting fail exceeded* | `0`: OK, `1`: BŁĄD |
| — | FC 2 | `52` (`0x0034`) | `2_0x0034` | `bool` / `r` | — | — | AL040 BLCD Alarm: Niska różnica ciśnień / *AL040 BLDC-alarm:Low delta pressure* | `0`: OK, `1`: BŁĄD |
| — | FC 2 | `53` (`0x0035`) | `2_0x0035` | `bool` / `r` | — | — | AL041 BLCD Alarm: Za wysoka temp czynnika / *AL041 BLDC-alarm:High discarge gas temp* | `0`: OK, `1`: BŁĄD |
| — | FC 2 | `54` (`0x0036`) | `2_0x0036` | `bool` / `r` | — | — | AL042 Ramka: Za wysoka wydajność Sprężarki / *AL042 Envelope-alarm:High compressor ratio* | `0`: OK, `1`: BŁĄD |
| — | FC 2 | `55` (`0x0037`) | `2_0x0037` | `bool` / `r` | — | — | AL043 Ramka: Za wysokie ciśnienie sprężania / *AL043 Envelope-alarm:High discharge press.* | `0`: OK, `1`: BŁĄD |
| — | FC 2 | `56` (`0x0038`) | `2_0x0038` | `bool` / `r` | — | — | AL044 Ramka: Za wysoki prąd / *AL044 Envelope-alarm:High current* | `0`: OK, `1`: BŁĄD |
| — | FC 2 | `57` (`0x0039`) | `2_0x0039` | `bool` / `r` | — | — | AL045 Ramka: Za wysokie ciśnienie ssania / *AL045 Envelope-alarm:High suction pressure* | `0`: OK, `1`: BŁĄD |
| — | FC 2 | `58` (`0x003A`) | `2_0x003A` | `bool` / `r` | — | — | AL046 Ramka: Za niska wydajność Sprężarki / *AL046 Envelope-alarm:Low compressor ratio* | `0`: OK, `1`: BŁĄD |
| — | FC 2 | `59` (`0x003B`) | `2_0x003B` | `bool` / `r` | — | — | AL047 Ramka: Za niska Różnica ciśnień / *AL047 Envelope-alarm:Low pressure diff.* | `0`: OK, `1`: BŁĄD |
| — | FC 2 | `60` (`0x003C`) | `2_0x003C` | `bool` / `r` | — | — | AL048 Ramka: Za niskie ciśnienie sprężania / *AL048 Envelope-alarm:Low discharge pressure* | `0`: OK, `1`: BŁĄD |
| — | FC 2 | `61` (`0x003D`) | `2_0x003D` | `bool` / `r` | — | — | AL049 Ramka: Za niskie ciśnienie ssania / *AL049 Envelope-alarm:Low suction pressure* | `0`: OK, `1`: BŁĄD |
| — | FC 2 | `62` (`0x003E`) | `2_0x003E` | `bool` / `r` | — | — | AL050 Ramka: Za wysoka temperatura sprężania / *AL050 Envelope-alarm:High discharge temp.* | `0`: OK, `1`: BŁĄD |
| — | FC 2 | `63` (`0x003F`) | `2_0x003F` | `bool` / `r` | — | — | AL051 Zasilanie+ Alarm: 01-Za duży prąd / *AL051 Power+ alarm:01-Overcurrent* | `0`: OK, `1`: BŁĄD |
| — | FC 2 | `64` (`0x0040`) | `2_0x0040` | `bool` / `r` | — | — | AL052 Zasilanie+ Alarm: 02-przeciążenie silnika / *AL052 Power+ alarm:02-Motor overload* | `0`: OK, `1`: BŁĄD |
| — | FC 2 | `65` (`0x0041`) | `2_0x0041` | `bool` / `r` | — | — | AL053 Zasilanie+ Alarm: 03: DCbus za wysokie napięcie / *AL053 Power+ alarm:03-DCbus overvoltage* | `0`: OK, `1`: BŁĄD |
| — | FC 2 | `66` (`0x0042`) | `2_0x0042` | `bool` / `r` | — | — | AL054 Zasilanie+ Alarm: 04: DCbus za niskie napięcie / *AL054 Power+ alarm:04-DCbus undervoltage* | `0`: OK, `1`: BŁĄD |
| — | FC 2 | `67` (`0x0043`) | `2_0x0043` | `bool` / `r` | — | — | AL055 Zasilanie+ Alarm: 05: Za wysoka temp. napędu / *AL055 Power+ alarm:05-Drive overtemp.* | `0`: OK, `1`: BŁĄD |
| — | FC 2 | `68` (`0x0044`) | `2_0x0044` | `bool` / `r` | — | — | AL056 Zasilanie+ Alarm: 06: Za niska temp. napędu / *AL056 Power+ alarm:06-Drive undertemp.* | `0`: OK, `1`: BŁĄD |
| — | FC 2 | `69` (`0x0045`) | `2_0x0045` | `bool` / `r` | — | — | AL057 Zasilanie+ Alarm: 07: Za duży prąd HW / *AL057 Power+ alarm:07-Overcurrent HW* | `0`: OK, `1`: BŁĄD |
| — | FC 2 | `70` (`0x0046`) | `2_0x0046` | `bool` / `r` | — | — | AL058 Zasilanie+ Alarm: 08: Za wysoka temp. silnika / *AL058 Power+ alarm:08-Motor overtemp.* | `0`: OK, `1`: BŁĄD |
| — | FC 2 | `71` (`0x0047`) | `2_0x0047` | `bool` / `r` | — | — | AL059 Zasilanie+ Alarm: 09: Błąd modulu IGBT / *AL059 Power+ alarm:09-IGBT module error* | `0`: OK, `1`: BŁĄD |
| — | FC 2 | `72` (`0x0048`) | `2_0x0048` | `bool` / `r` | — | — | AL060 Zasilanie+ Alarm: 10: Błąd płyty głównej / *AL060 Power+ alarm:10-CPU error* | `0`: OK, `1`: BŁĄD |
| — | FC 2 | `73` (`0x0049`) | `2_0x0049` | `bool` / `r` | — | — | AL061 Zasilanie+ Alarm: 11: domyślne parametry / *AL061 Power+ alarm:11-Parameter default* | `0`: OK, `1`: BŁĄD |
| — | FC 2 | `74` (`0x004A`) | `2_0x004A` | `bool` / `r` | — | — | AL062 Zasilanie+ Alarm: 12: DCbus zakłócenia / *AL062 Power+ alarm:12-DCbus ripple* | `0`: OK, `1`: BŁĄD |
| — | FC 2 | `75` (`0x004B`) | `2_0x004B` | `bool` / `r` | — | — | AL063 Zasilanie+ Alarm: 13: Brak komunikacji / *AL063 Power+ alarm:13-Data comm. Fault* | `0`: OK, `1`: BŁĄD |
| — | FC 2 | `76` (`0x004C`) | `2_0x004C` | `bool` / `r` | — | — | AL064 Zasilanie+ Alarm: 14: Błąd termistora / *AL064 Power+ alarm:14-Thermistor fault* | `0`: OK, `1`: BŁĄD |
| — | FC 2 | `77` (`0x004D`) | `2_0x004D` | `bool` / `r` | — | — | AL065 Zasilanie+ Alarm: 15: Błąd autoregulacji / *AL065 Power+ alarm:15-Autotuning fault* | `0`: OK, `1`: BŁĄD |
| — | FC 2 | `78` (`0x004E`) | `2_0x004E` | `bool` / `r` | — | — | AL066 Zasilanie+ Alarm: 16:  Brak napędu / *AL066 Power+ alarm:16-Drive disabled* | `0`: OK, `1`: BŁĄD |
| — | FC 2 | `79` (`0x004F`) | `2_0x004F` | `bool` / `r` | — | — | AL067 Zasilanie+ Alarm: 17: Błąd fazy silnika / *AL067 Power+ alarm:17-Motor phase fault* | `0`: OK, `1`: BŁĄD |
| — | FC 2 | `80` (`0x0050`) | `2_0x0050` | `bool` / `r` | — | — | AL068 Zasilanie+ Alarm: 18: Błąd wentylatora / *AL068 Power+ alarm:18-Internal fan fault* | `0`: OK, `1`: BŁĄD |
| — | FC 2 | `81` (`0x0051`) | `2_0x0051` | `bool` / `r` | — | — | AL069 Zasilanie+ Alarm: 19: Błąd Prędkości / *AL069 Power+ alarm:19-Speed fault* | `0`: OK, `1`: BŁĄD |
| — | FC 2 | `82` (`0x0052`) | `2_0x0052` | `bool` / `r` | — | — | AL070 Zasilanie+ Alarm: 20: Błąd modulu PFC / *AL070 Power+ alarm:20-PFC module error* | `0`: OK, `1`: BŁĄD |
| — | FC 2 | `83` (`0x0053`) | `2_0x0053` | `bool` / `r` | — | — | AL071 Zasilanie+ Alarm: 21: Za wysokie napięcie PFC / *AL071 Power+ alarm:21-PFC overvoltage* | `0`: OK, `1`: BŁĄD |
| — | FC 2 | `84` (`0x0054`) | `2_0x0054` | `bool` / `r` | — | — | AL072 Zasilanie+ Alarm: 22: Za niskie napięcie PFC / *AL072 Power+ alarm:22-PFC undervoltage* | `0`: OK, `1`: BŁĄD |
| — | FC 2 | `85` (`0x0055`) | `2_0x0055` | `bool` / `r` | — | — | AL073 Zasilanie+ Alarm: 23: Błąd STO / *AL073 Power+ alarm:23-STO DetectionError* | `0`: OK, `1`: BŁĄD |
| — | FC 2 | `86` (`0x0056`) | `2_0x0056` | `bool` / `r` | — | — | AL074 Zasilanie+ Alarm: 24: Błąd STO / *AL074 Power+ alarm:24-STO DetectionError* | `0`: OK, `1`: BŁĄD |
| — | FC 2 | `87` (`0x0057`) | `2_0x0057` | `bool` / `r` | — | — | AL075 Zasilanie+ Alarm: 25: Brak uziemienia / *AL075 Power+ alarm:25-Ground fault* | `0`: OK, `1`: BŁĄD |
| — | FC 2 | `88` (`0x0058`) | `2_0x0058` | `bool` / `r` | — | — | AL076 Zasilanie+ Alarm: 26: Błąd wewnetrzny 1 / *AL076 Power+ alarm:26-Internal error 1* | `0`: OK, `1`: BŁĄD |
| — | FC 2 | `89` (`0x0059`) | `2_0x0059` | `bool` / `r` | — | — | AL077 Zasilanie+ Alarm: 27:  Błąd wewnetrzny 2 / *AL077 Power+ alarm:27-Internal error 2* | `0`: OK, `1`: BŁĄD |
| — | FC 2 | `90` (`0x005A`) | `2_0x005A` | `bool` / `r` | — | — | AL078 Zasilanie+ Alarm: 28: przeciążenie napędu / *AL078 Power+ alarm:28-Drive overload* | `0`: OK, `1`: BŁĄD |
| — | FC 2 | `91` (`0x005B`) | `2_0x005B` | `bool` / `r` | — | — | AL079 Zasilanie+ Alarm: 29: Błąd bezpieczeństwa uC / *AL079 Power+ alarm:29-uC safety fault* | `0`: OK, `1`: BŁĄD |
| — | FC 2 | `92` (`0x005C`) | `2_0x005C` | `bool` / `r` | — | — | AL080 Zasilanie+ Alarm: 98: Nieoczekiwany restart / *AL080 Power+ alarm:98-Unexpected restart* | `0`: OK, `1`: BŁĄD |
| — | FC 2 | `93` (`0x005D`) | `2_0x005D` | `bool` / `r` | — | — | AL081 Zasilanie+ Alarm: 99:  Nieoczekiwane zatrzymanie / *AL081 Power+ alarm:99-Unexpected stop* | `0`: OK, `1`: BŁĄD |
| — | FC 2 | `94` (`0x005E`) | `2_0x005E` | `bool` / `r` | — | — | AL082 Zasilanie+ alarm bezpiecz.:01 Pomiar prądu / *AL082 Power+ safety alarm:01-Current meas.fault* | `0`: OK, `1`: BŁĄD |
| — | FC 2 | `95` (`0x005F`) | `2_0x005F` | `bool` / `r` | — | — | AL083 Zasilanie+ alarm bezpiecz.:02 prąd niezrówn. / *AL083 Power+ safety alarm:02-Current unbalanced* | `0`: OK, `1`: BŁĄD |
| — | FC 2 | `96` (`0x0060`) | `2_0x0060` | `bool` / `r` | — | — | AL084 Zasilanie+ alarm bezpiecz.:03 przeciążenie / *AL084 Power+ safety alarm:03-Over current* | `0`: OK, `1`: BŁĄD |
| — | FC 2 | `97` (`0x0061`) | `2_0x0061` | `bool` / `r` | — | — | AL085 Zasilanie+ alarm bezpiecz.:04 Alarm STO / *AL085 Power+ safety alarm:04-STO alarm* | `0`: OK, `1`: BŁĄD |
| — | FC 2 | `98` (`0x0062`) | `2_0x0062` | `bool` / `r` | — | — | AL086 Zasilanie+ alarm bezpiecz.:05 Alarm płyty STO / *AL086 Power+ safety alarm:05-STO hardware alarm* | `0`: OK, `1`: BŁĄD |
| — | FC 2 | `99` (`0x0063`) | `2_0x0063` | `bool` / `r` | — | — | AL087 Zasilanie+ alarm bezpiecz.:06 Brak zasilania / *AL087 Power+ safety alarm:06-PowerSupply missing* | `0`: OK, `1`: BŁĄD |
| — | FC 2 | `100` (`0x0064`) | `2_0x0064` | `bool` / `r` | — | — | AL088 Zasilanie+ alarm bezpiecz.:07 Błąd buf polec HV / *AL088 Power+ safety alarm:07-HW fault cmd.buffer* | `0`: OK, `1`: BŁĄD |
| — | FC 2 | `101` (`0x0065`) | `2_0x0065` | `bool` / `r` | — | — | AL089 Zasilanie+ alarm bezpiecz.:08 Błąd grzalki HV / *AL089 Power+ safety alarm:08-HW fault heater c.* | `0`: OK, `1`: BŁĄD |
| — | FC 2 | `102` (`0x0066`) | `2_0x0066` | `bool` / `r` | — | — | AL090 Zasilanie+ alarm bezpiecz.:09 Błąd komunikacji / *AL090 Power+ safety alarm:09-Data comm. Fault* | `0`: OK, `1`: BŁĄD |
| — | FC 2 | `103` (`0x0067`) | `2_0x0067` | `bool` / `r` | — | — | AL091 Zasilanie+ alarm bezpiecz.:10 Zatrzym sprez. / *AL091 Power+ safety alarm:10-Compr. stall detect* | `0`: OK, `1`: BŁĄD |
| — | FC 2 | `104` (`0x0068`) | `2_0x0068` | `bool` / `r` | — | — | AL092 Zasilanie+ alarm bezpiecz.:11 DCbus przeciaz. / *AL092 Power+ safety alarm:11-DCbus over current* | `0`: OK, `1`: BŁĄD |
| — | FC 2 | `105` (`0x0069`) | `2_0x0069` | `bool` / `r` | — | — | AL093 Zasilanie+ alarm bezpiecz.:12 prąd HWF DCBus / *AL093 Power+ safety alarm:12-HWF DCbus current* | `0`: OK, `1`: BŁĄD |
| — | FC 2 | `106` (`0x006A`) | `2_0x006A` | `bool` / `r` | — | — | AL094 Zasilanie+ alarm bezpiecz.:13 napięcie DCbus / *AL094 Power+ safety alarm:13-DCbus voltage* | `0`: OK, `1`: BŁĄD |
| — | FC 2 | `107` (`0x006B`) | `2_0x006B` | `bool` / `r` | — | — | AL095 Zasilanie+ alarm bezpiecz.:14 Nap. HWF DCbus / *AL095 Power+ safety alarm:14-HWF DCbus voltage* | `0`: OK, `1`: BŁĄD |
| — | FC 2 | `108` (`0x006C`) | `2_0x006C` | `bool` / `r` | — | — | AL096 Zasilanie+ alarm bezpiecz.:15 napięcie wejściowe / *AL096 Power+ safety alarm:15-Input voltage* | `0`: OK, `1`: BŁĄD |
| — | FC 2 | `109` (`0x006D`) | `2_0x006D` | `bool` / `r` | — | — | AL097 Zasilanie+ alarm bezpiecz.:16 Nap. Wej. HWF / *AL097 Power+ safety alarm:16-HWF input voltage* | `0`: OK, `1`: BŁĄD |
| — | FC 2 | `110` (`0x006E`) | `2_0x006E` | `bool` / `r` | — | — | AL098 Zasilanie+ alarm bezpiecz.:17 DCbus zasilania / *AL098 Power+ safety alarm:17-DCbus power alarm* | `0`: OK, `1`: BŁĄD |
| — | FC 2 | `111` (`0x006F`) | `2_0x006F` | `bool` / `r` | — | — | AL099 Zasilanie+ alarm bezpiecz.:18 HWF zasilanie / *AL099 Power+ safety alarm:18-HWF power mismatch* | `0`: OK, `1`: BŁĄD |
| — | FC 2 | `112` (`0x0070`) | `2_0x0070` | `bool` / `r` | — | — | AL100 Zasilanie+ alarm bezpiecz.:19 NTC przekr.temp. / *AL100 Power+ safety alarm:19-NTC over temp.* | `0`: OK, `1`: BŁĄD |
| — | FC 2 | `113` (`0x0071`) | `2_0x0071` | `bool` / `r` | — | — | AL100 Zasilanie+ alarm bezpiecz.:20 NTC za nis.temp. / *AL100 Power+ safety alarm:20-NTC under temp.* | `0`: OK, `1`: BŁĄD |
| — | FC 2 | `114` (`0x0072`) | `2_0x0072` | `bool` / `r` | — | — | AL101 Zasilanie+ alarm bezpiecz.:21 Błąd NTC / *AL102 Power+ safety alarm:21-NTC fault* | `0`: OK, `1`: BŁĄD |
| — | FC 2 | `115` (`0x0073`) | `2_0x0073` | `bool` / `r` | — | — | AL103 Zasilanie+ alarm bezpiecz.:22 Synchr HWF / *AL103 Power+ safety alarm:22-HWF sync fault* | `0`: OK, `1`: BŁĄD |
| — | FC 2 | `116` (`0x0074`) | `2_0x0074` | `bool` / `r` | — | — | AL104 Zasilanie+ alarm bezpiecz.:23 Brak parametru / *AL104 Power+ safety alarm:23-Invalid parameter* | `0`: OK, `1`: BŁĄD |
| — | FC 2 | `117` (`0x0075`) | `2_0x0075` | `bool` / `r` | — | — | AL105 Zasilanie+ alarm bezpiecz.:24 Błąd FW / *AL105 Power+ safety alarm:24-FW fault* | `0`: OK, `1`: BŁĄD |
| — | FC 2 | `118` (`0x0076`) | `2_0x0076` | `bool` / `r` | — | — | AL106 Zasilanie+ alarm bezpiecz.:25 Błąd HW / *AL106 Power+ safety alarm:25-HW fault* | `0`: OK, `1`: BŁĄD |
| — | FC 2 | `119` (`0x0077`) | `2_0x0077` | `bool` / `r` | — | — | AL107 Zasilanie+ alarm bezpiecz.:26 zarezerwowany / *AL107 Power+ safety alarm:26-reseved* | `0`: OK, `1`: BŁĄD |
| — | FC 2 | `120` (`0x0078`) | `2_0x0078` | `bool` / `r` | — | — | AL108 Zasilanie+ alarm bezpiecz.:27 zarezerwowany / *AL108 Power+ safety alarm:27-reseved* | `0`: OK, `1`: BŁĄD |
| — | FC 2 | `121` (`0x0079`) | `2_0x0079` | `bool` / `r` | — | — | AL109 Zasilanie+ alarm bezpiecz.:28 zarezerwowany / *AL109 Power+ safety alarm:28-reseved* | `0`: OK, `1`: BŁĄD |
| — | FC 2 | `122` (`0x007A`) | `2_0x007A` | `bool` / `r` | — | — | AL110 Zasilanie+ alarm bezpiecz.:29 zarezerwowany / *AL110 Power+ safety alarm:29-reseved* | `0`: OK, `1`: BŁĄD |
| — | FC 2 | `123` (`0x007B`) | `2_0x007B` | `bool` / `r` | — | — | AL111 Zasilanie+ alarm bezpiecz.:30 zarezerwowany / *AL111 Power+ safety alarm:30-reseved* | `0`: OK, `1`: BŁĄD |
| — | FC 2 | `124` (`0x007C`) | `2_0x007C` | `bool` / `r` | — | — | AL112 Zasilanie+ alarm bezpiecz.:31 zarezerwowany / *AL112 Power+ safety alarm:31-reseved* | `0`: OK, `1`: BŁĄD |
| — | FC 2 | `125` (`0x007D`) | `2_0x007D` | `bool` / `r` | — | — | AL113 Zasilanie+ alarm bezpiecz.:32 zarezerwowany / *AL113 Power+ safety alarm:32-reseved* | `0`: OK, `1`: BŁĄD |
| — | FC 2 | `126` (`0x007E`) | `2_0x007E` | `bool` / `r` | — | — | AL114 Zasilanie+ alarm: Zasilanie+ niepodłączony / *AL114 Power+ alarm:Power+ offline* | `0`: OK, `1`: BŁĄD |
| — | FC 2 | `127` (`0x007F`) | `2_0x007F` | `bool` / `r` | — | — | AL115 EEV alarm: Niskie przegrzanie / *AL115 EEV alarm:Low superheat* | `0`: OK, `1`: BŁĄD |
| — | FC 2 | `128` (`0x0080`) | `2_0x0080` | `bool` / `r` | — | — | AL116 EEV alarm: LOP / *AL116 EEV alarm:LOP* | `0`: OK, `1`: BŁĄD |
| — | FC 2 | `129` (`0x0081`) | `2_0x0081` | `bool` / `r` | — | — | AL117 EEV alarm: MOP / *AL117 EEV alarm:MOP* | `0`: OK, `1`: BŁĄD |
| — | FC 2 | `130` (`0x0082`) | `2_0x0082` | `bool` / `r` | — | — | AL118 EEV alarm: Wysoka temp. skraplacza / *AL118 EEV alarm:High condens.temp.* | `0`: OK, `1`: BŁĄD |
| — | FC 2 | `131` (`0x0083`) | `2_0x0083` | `bool` / `r` | — | — | AL119 EEV alarm: Niska temp. skraplacza / *AL119 EEV alarm:Low suction temp.* | `0`: OK, `1`: BŁĄD |
| — | FC 2 | `132` (`0x0084`) | `2_0x0084` | `bool` / `r` | — | — | AL120 EEV alarm: Błąd silnika / *AL120 EEV alarm:Motor error* | `0`: OK, `1`: BŁĄD |
| — | FC 2 | `133` (`0x0085`) | `2_0x0085` | `bool` / `r` | — | — | AL121 EEV alarm: Samoregulacja / *AL121 EEV alarm:Self Tuning* | `0`: OK, `1`: BŁĄD |
| — | FC 2 | `134` (`0x0086`) | `2_0x0086` | `bool` / `r` | — | — | AL122 EEV alarm: Wyłaczenie bezpieczeństwa / *AL122 EEV alarm:Emergency closing* | `0`: OK, `1`: BŁĄD |
| — | FC 2 | `135` (`0x0087`) | `2_0x0087` | `bool` / `r` | — | — | AL123 EEV alarm: Różnica temperatur / *AL123 EEV alarm:Temperature delta* | `0`: OK, `1`: BŁĄD |
| — | FC 2 | `136` (`0x0088`) | `2_0x0088` | `bool` / `r` | — | — | AL124 EEV alarm: Różnica ciśnień / *AL124 EEV alarm:Pressure delta* | `0`: OK, `1`: BŁĄD |
| — | FC 2 | `137` (`0x0089`) | `2_0x0089` | `bool` / `r` | — | — | AL125 EEV alarm: Zakres parametrów / *AL125 EEV alarm:Param.range error* | `0`: OK, `1`: BŁĄD |
| — | FC 2 | `138` (`0x008A`) | `2_0x008A` | `bool` / `r` | — | — | AL126 EEV alarm: Pozycja serwisowa / *AL126 EEV alarm:ServicePosit% err* | `0`: OK, `1`: BŁĄD |
| — | FC 2 | `139` (`0x008B`) | `2_0x008B` | `bool` / `r` | — | — | AL127 EEV alarm: Błąd ID Zawóróru / *AL127 EEV alarm:ValveID pin error* | `0`: OK, `1`: BŁĄD |
| — | FC 2 | `140` (`0x008C`) | `2_0x008C` | `bool` / `r` | — | — | AL128 Niskie ciśnienie / *AL128 Low press alarm* | `0`: OK, `1`: BŁĄD |
| — | FC 2 | `141` (`0x008D`) | `2_0x008D` | `bool` / `r` | — | — | AL129 Wysokie ciśnienie / *AL129 High press alarm* | `0`: OK, `1`: BŁĄD |
| — | FC 2 | `142` (`0x008E`) | `2_0x008E` | `bool` / `r` | — | — | AL130 Błąd czujnik temp. sprężania / *AL130 Disc.temp.probe error* | `0`: OK, `1`: BŁĄD |
| — | FC 2 | `143` (`0x008F`) | `2_0x008F` | `bool` / `r` | — | — | AL131 Błąd czujnik temp. ssania / *AL131 Suct.temp.probe error* | `0`: OK, `1`: BŁĄD |
| — | FC 2 | `144` (`0x0090`) | `2_0x0090` | `bool` / `r` | — | — | AL132 Błąd czujnik ciśnienia sprężania / *AL132 Disc.press.probe error* | `0`: OK, `1`: BŁĄD |
| — | FC 2 | `145` (`0x0091`) | `2_0x0091` | `bool` / `r` | — | — | AL133 Błąd czujnika ciśnienia ssania / *AL133 Suct.press.probe error* | `0`: OK, `1`: BŁĄD |
| — | FC 2 | `146` (`0x0092`) | `2_0x0092` | `bool` / `r` | — | — | AL134 Błąd czujnika temperatury zbiornika cwu / *AL134 Tank temp.probe error* | `0`: OK, `1`: BŁĄD |
| — | FC 2 | `147` (`0x0093`) | `2_0x0093` | `bool` / `r` | — | — | AL135 Błąd czujnika temp. ssania EVI / *AL135 EVI SuctT.probe error* | `0`: OK, `1`: BŁĄD |
| — | FC 2 | `148` (`0x0094`) | `2_0x0094` | `bool` / `r` | — | — | AL136 Błąd czujnika ciśnienia EVI / *AL136 EVI SuctP.probe error* | `0`: OK, `1`: BŁĄD |
| — | FC 2 | `149` (`0x0095`) | `2_0x0095` | `bool` / `r` | — | — | AL137 Alarm czujnika Przepływu / *AL137 Flow switch alarm* | `0`: OK, `1`: BŁĄD |
| — | FC 2 | `150` (`0x0096`) | `2_0x0096` | `bool` / `r` | — | — | AL138 Alarm wysoka temperatura / *AL138 High temp. alarm* | `0`: OK, `1`: BŁĄD |
| — | FC 2 | `151` (`0x0097`) | `2_0x0097` | `bool` / `r` | — | — | AL139 Alarm niska temperatura / *AL139 Low temp. alarm* | `0`: OK, `1`: BŁĄD |
| — | FC 2 | `152` (`0x0098`) | `2_0x0098` | `bool` / `r` | — | — | AL140 Alarm Różnica temperatur / *AL140 Temp.delta alarm* | `0`: OK, `1`: BŁĄD |
| — | FC 2 | `153` (`0x0099`) | `2_0x0099` | `bool` / `r` | — | — | AL141 EVI alarm: Zakres parametru / *AL141 EVI alarm:Param.range error* | `0`: OK, `1`: BŁĄD |
| — | FC 2 | `154` (`0x009A`) | `2_0x009A` | `bool` / `r` | — | — | AL142 EVI alarm: Niskie przegrzanie / *AL142 EVI alarm:Low superheat* | `0`: OK, `1`: BŁĄD |
| — | FC 2 | `155` (`0x009B`) | `2_0x009B` | `bool` / `r` | — | — | AL143 EVI alarm: LOP / *AL143 EVI alarm:LOP* | `0`: OK, `1`: BŁĄD |
| — | FC 2 | `156` (`0x009C`) | `2_0x009C` | `bool` / `r` | — | — | AL144 EVI alarm: MOP / *AL144 EVI alarm:MOP* | `0`: OK, `1`: BŁĄD |
| — | FC 2 | `157` (`0x009D`) | `2_0x009D` | `bool` / `r` | — | — | AL145 EVI alarm: Wysoka temp. skraplacza / *AL145 EVI alarm:High condens.temp.* | `0`: OK, `1`: BŁĄD |
| — | FC 2 | `158` (`0x009E`) | `2_0x009E` | `bool` / `r` | — | — | AL146 EVI alarm: Niskie cisn. ssania / *AL146 EVI alarm:Low suction temp.* | `0`: OK, `1`: BŁĄD |
| — | FC 2 | `159` (`0x009F`) | `2_0x009F` | `bool` / `r` | — | — | AL147 EVI alarm: Błąd silnika / *AL147 EVI alarm:Motor error* | `0`: OK, `1`: BŁĄD |
| — | FC 2 | `160` (`0x00A0`) | `2_0x00A0` | `bool` / `r` | — | — | AL148 EVI alarm: Samoregulacja / *AL148 EVI alarm:Self Tuning* | `0`: OK, `1`: BŁĄD |
| — | FC 2 | `161` (`0x00A1`) | `2_0x00A1` | `bool` / `r` | — | — | AL149 EVI alarm: Wyłaczenie bezpieczeństwa / *AL149 EVI alarm:Emergency closing* | `0`: OK, `1`: BŁĄD |
| — | FC 2 | `162` (`0x00A2`) | `2_0x00A2` | `bool` / `r` | — | — | AL150 EVI alarm: Błąd pozycji serwisowej / *AL150 EVI alarm:ServicePosit% err* | `0`: OK, `1`: BŁĄD |
| — | FC 2 | `163` (`0x00A3`) | `2_0x00A3` | `bool` / `r` | — | — | AL151 EVI alarm: Błąd ID Zawóróru / *AL151 EVI alarm:ValveID pin error* | `0`: OK, `1`: BŁĄD |
| — | FC 2 | `164` (`0x00A4`) | `2_0x00A4` | `bool` / `r` | — | — | AL152 Błąd zasilania / *AL152 Supply power error* | `0`: OK, `1`: BŁĄD |
| — | FC 2 | `165` (`0x00A5`) | `2_0x00A5` | `bool` / `r` | — | — | AL153 Błąd Wentylatora 1 / *AL153 Fan1 fault* | `0`: OK, `1`: BŁĄD |
| — | FC 2 | `166` (`0x00A6`) | `2_0x00A6` | `bool` / `r` | — | — | AL154 Błąd Wentylatora 2 / *AL154 Fan2 fault* | `0`: OK, `1`: BŁĄD |
| — | FC 2 | `167` (`0x00A7`) | `2_0x00A7` | `bool` / `r` | — | — | AL155 Rozłączenie wentylatorów / *AL155 Fans Offline* | `0`: OK, `1`: BŁĄD |
| — | FC 2 | `168` (`0x00A8`) | `2_0x00A8` | `bool` / `r` | — | — | AL165 Rozłączenie Slave1 / *AL165 Slave1 Offline* | `0`: OK, `1`: BŁĄD |
| — | FC 2 | `169` (`0x00A9`) | `2_0x00A9` | `bool` / `r` | — | — | AL166 Rozłączenie Master / *AL166 Master Offline* | `0`: OK, `1`: BŁĄD |
| — | FC 2 | `170` (`0x00AA`) | `2_0x00AA` | `bool` / `r` | — | — | AL167 Rozłączenie Slave2 / *AL167 Slave2 Offline* | `0`: OK, `1`: BŁĄD |
| — | FC 2 | `171` (`0x00AB`) | `2_0x00AB` | `bool` / `r` | — | — | AL168 Rozłączenie Slave3 / *AL168 Slave3 Offline* | `0`: OK, `1`: BŁĄD |
| — | FC 2 | `172` (`0x00AC`) | `2_0x00AC` | `bool` / `r` | — | — | AL169 Rozłączenie Slave4 / *AL169 Slave4 Offline* | `0`: OK, `1`: BŁĄD |
| — | FC 2 | `173` (`0x00AD`) | `2_0x00AD` | `bool` / `r` | — | — | AL170 Rozłączenie Slave5 / *AL170 Slave5 Offline* | `0`: OK, `1`: BŁĄD |
| — | FC 2 | `174` (`0x00AE`) | `2_0x00AE` | `bool` / `r` | — | — | AL171 Rozłączenie Slave6 / *AL171 Slave6 Offline* | `0`: OK, `1`: BŁĄD |
| — | FC 2 | `175` (`0x00AF`) | `2_0x00AF` | `bool` / `r` | — | — | AL172 Rozłączenie Slave7 / *AL172 Slave7 Offline* | `0`: OK, `1`: BŁĄD |
| — | FC 2 | `176` (`0x00B0`) | `2_0x00B0` | `bool` / `r` | — | — | AL173 Rozłączenie Slave8 / *AL173 Slave8 Offline* | `0`: OK, `1`: BŁĄD |
| — | FC 2 | `177` (`0x00B1`) | `2_0x00B1` | `bool` / `r` | — | — | AL174 Rozłączenie Slave9 / *AL174 Slave9 Offline* | `0`: OK, `1`: BŁĄD |
| — | FC 2 | `239` (`0x00EF`) | `2_0x00EF` | `bool` / `r` | — | — | Al_LowAmbTemp.Active | `0`: OK, `1`: BŁĄD |
| — | FC 2 | `198` (`0x00C6`) | `2_0x00C6` | `bool` / `r` | — | — | Al_AuxController_Prb_WaterTankPumpTemp.Active | `0`: OK, `1`: ERROR |
| — | FC 2 | `199` (`0x00C7`) | `2_0x00C7` | `bool` / `r` | — | — | Al_AuxController_Prb_FloorHeatPumpTemp.Active | `0`: OK, `1`: ERROR |
| — | FC 2 | `200` (`0x00C8`) | `2_0x00C8` | `bool` / `r` | — | — | Al_AuxController_Prb_WaterTankTemp.Active | `0`: OK, `1`: ERROR |
| — | FC 2 | `201` (`0x00C9`) | `2_0x00C9` | `bool` / `r` | — | — | Al_AuxController_Prb_SolarPumpTemp.Active | `0`: OK, `1`: ERROR |
| — | FC 2 | `202` (`0x00CA`) | `2_0x00CA` | `bool` / `r` | — | — | Al_Offline_AuxController.Active | `0`: OK, `1`: ERROR |
| — | FC 2 | `190` (`0x00BE`) | `2_0x00BE` | `bool` / `r` | — | — | Al_HeaterOverheat.Active | `0`: OK, `1`: ERROR |
| — | FC 2 | `188` (`0x00BC`) | `2_0x00BC` | `bool` / `r` | — | — | Al_Offline_ElectricMeter.Active | `0`: OK, `1`: ERROR |
| — | FC 2 | `196` (`0x00C4`) | `2_0x00C4` | `bool` / `r` | — | — | Al_AuxController_Retain.Active | `0`: OK, `1`: ERROR |
| — | FC 2 | `197` (`0x00C5`) | `2_0x00C5` | `bool` / `r` | — | — | Al_AuxController_RetainWriteError.Active | `0`: OK, `1`: ERROR |
| — | FC 2 | `212` (`0x00D4`) | `2_0x00D4` | `bool` / `r` | — | — | Al_LowEvapTemp.Active | `0`: OK, `1`: ERROR |

<a id="strona-11"></a>

### Strona 11: Krzywe pogodowe i tryb wentylatora (`Fan Mode`) (43 parametrów)

| Status | FC | Adres | Nazwa techniczna | Typ / R/W | Skala / Zakres | Jedn. | Opis (PL / EN) | Wartości (menu) |
| :---: | :---: | :---: | :--- | :---: | :--- | :---: | :--- | :--- |
| — | FC 3 | `263` (`0x0107`) | `0x0107` | `int16` / `w` | k=0.1 | — | Max Pręd Sprężarki TrybNocny / *Fan NightMode Comp max Speed（rps）* | — |
| — | FC 3 | `264` (`0x0108`) | `0x0108` | `int16` / `w` | k=0.1 | — | Max Pręd Wentyl Tryb Nocny / *Fan NightMode Fan max Speed（rps）* | — |
| — | FC 3 | `265` (`0x0109`) | `0x0109` | `int16` / `w` | k=0.1, [0..80] | — | 4<Temp.Zewn.<=9 / *4<AmbTemp<=9* | — |
| — | FC 3 | `266` (`0x010A`) | `0x010A` | `int16` / `w` | k=0.1, [0..80] | — | -3<Temp.Zewn. <=4 / *-3< AmbTemp <=4* | — |
| — | FC 3 | `267` (`0x010B`) | `0x010B` | `int16` / `w` | k=0.1, [0..80] | — | -9<Temp.Zewn.<=-3 / *-9<AmbTemp<=-3* | — |
| — | FC 3 | `268` (`0x010C`) | `0x010C` | `int16` / `w` | k=0.1, [0..80] | — | -15<Temp.Zewn.<=-9 / *-15<AmbTemp<=-9* | — |
| — | FC 3 | `269` (`0x010D`) | `0x010D` | `int16` / `w` | k=0.1, [0..80] | — | Temp.Zewn.<=-15 / *AmbTemp<=-15* | — |
| — | FC 3 | `270` (`0x010E`) | `0x010E` | `int16` / `w` | k=0.1, [0..80] | — | 9<Temp.Zewn. / *9<AmbTemp* | — |
| — | FC 3 | `271` (`0x010F`) | `0x010F` | `int16` / `w` | k=0.1, [0..80] | — | 38<Temp.Zewn. / *38<AmbTemp* | — |
| — | FC 3 | `272` (`0x0110`) | `0x0110` | `int16` / `w` | k=0.1, [0..80] | — | 33<Temp.Zewn.<=38 / *33<AmbTemp<=38* | — |
| — | FC 3 | `273` (`0x0111`) | `0x0111` | `int16` / `w` | k=0.1, [0..80] | — | 30<Temp.Zewn.<=33 / *30<AmbTemp<=33* | — |
| — | FC 3 | `274` (`0x0112`) | `0x0112` | `int16` / `w` | k=0.1, [0..80] | — | 26<Temp.Zewn.<=30 / *26<AmbTemp<=30* | — |
| — | FC 3 | `275` (`0x0113`) | `0x0113` | `int16` / `w` | k=0.1, [0..80] | — | Temp.Zewn.<=26 / *AmbTemp<=26* | — |
| ✅ | FC 3 | `276` (`0x0114`) | `0x0114` | `int16` / `w` | k=0.1 | — | Tryb Chłodz. TempZewn. X1 / *Cooling mode Amb. X1* | — |
| ✅ | FC 3 | `277` (`0x0115`) | `0x0115` | `int16` / `w` | k=0.1 | — | Tryb Chłodz. TempZewn. X2 / *Cooling mode Amb. X2* | — |
| ✅ | FC 3 | `278` (`0x0116`) | `0x0116` | `int16` / `w` | k=0.1 | — | TrybChłodz. TempZewn. X3 / *Cooling mode Amb. X3* | — |
| ✅ | FC 3 | `279` (`0x0117`) | `0x0117` | `int16` / `w` | k=0.1 | — | Tryb Chłodz. TempZewn. X4 / *Cooling mode Amb. X4* | — |
| ✅ | FC 3 | `280` (`0x0118`) | `0x0118` | `int16` / `w` | k=0.1 | — | Tryb Ogrz. TempZewn. X1 / *Heating mode Amb. X1* | — |
| ✅ | FC 3 | `281` (`0x0119`) | `0x0119` | `int16` / `w` | k=0.1 | — | Tryb Ogrz. TempZewn. X2 / *Heating mode Amb. X2* | — |
| ✅ | FC 3 | `282` (`0x011A`) | `0x011A` | `int16` / `w` | k=0.1 | — | Tryb Ogrz. TempZewn. X3 / *Heating mode Amb. X3* | — |
| ✅ | FC 3 | `283` (`0x011B`) | `0x011B` | `int16` / `w` | k=0.1 | — | Tryb Ogrz. TempZewn.. X4 / *Heating mode Amb. X4* | — |
| ✅ | FC 3 | `284` (`0x011C`) | `0x011C` | `int16` / `w` | k=0.1 | — | Tryb CWU TempZewn. X1 / *H.W mode Amb. X1* | — |
| ✅ | FC 3 | `285` (`0x011D`) | `0x011D` | `int16` / `w` | k=0.1 | — | Tryb CWU TempZewn.. X2 / *H.W mode Amb. X2* | — |
| ✅ | FC 3 | `286` (`0x011E`) | `0x011E` | `int16` / `w` | k=0.1 | — | Tryb CWU TempZewn.. X3 / *H.W mode Amb. X3* | — |
| ✅ | FC 3 | `287` (`0x011F`) | `0x011F` | `int16` / `w` | k=0.1 | — | Tryb CWU TempZewn.. X4 / *H.W mode Amb. X4* | — |
| ✅ | FC 3 | `336` (`0x0150`) | `0x0150` | `int16` / `w` | k=0.1, [12..40] | — | Tryb Chłodzenia Woda Y1 / *Cooling mode Water Y1* | — |
| ✅ | FC 3 | `288` (`0x0120`) | `0x0120` | `int16` / `w` | k=0.1, [12..40] | — | Tryb Chłodz. Nastawa Y2 / *Cooling mode Water Y2* | — |
| ✅ | FC 3 | `289` (`0x0121`) | `0x0121` | `int16` / `w` | k=0.1, [12..40] | — | Tryb Chłodz. Nastawa Y3 / *Cooling mode Water Y3* | — |
| ✅ | FC 3 | `290` (`0x0122`) | `0x0122` | `int16` / `w` | k=0.1, [12..40] | — | Tryb Chłodz. Nastawa Y4 / *Cooling mode Water Y4* | — |
| ✅ | FC 3 | `291` (`0x0123`) | `0x0123` | `int16` / `w` | k=0.1, [10..0x0049] | — | Tryb Ogrz. Nastawa Y1 / *Heating mode Water Y1* | — |
| ✅ | FC 3 | `292` (`0x0124`) | `0x0124` | `int16` / `w` | k=0.1, [10..0x0049] | — | Tryb Ogrz. Nastawa Y2 / *Heating mode Water Y2* | — |
| ✅ | FC 3 | `293` (`0x0125`) | `0x0125` | `int16` / `w` | k=0.1, [10..0x0049] | — | Tryb Ogrz. Nastawa Y3 / *Heating mode Water Y3* | — |
| ✅ | FC 3 | `337` (`0x0151`) | `0x0151` | `int16` / `w` | k=0.1, [10..0x0049] | — | Tryb Ogrzewania Woda Y4 / *Heating mode Water Y4* | — |
| ✅ | FC 3 | `294` (`0x0126`) | `0x0126` | `int16` / `w` | k=0.1, [10..0x0049] | — | Tryb CWU Nastawa Y1 / *H.W mode Water Y1* | — |
| ✅ | FC 3 | `295` (`0x0127`) | `0x0127` | `int16` / `w` | k=0.1, [10..0x0049] | — | Tryb CWU Nastawa Y2 / *H.W mode Water Y2* | — |
| ✅ | FC 3 | `296` (`0x0128`) | `0x0128` | `int16` / `w` | k=0.1, [10..0x0049] | — | Tryb CWU nastawa Y3 / *H.W mode Water Y3* | — |
| ✅ | FC 3 | `338` (`0x0152`) | `0x0152` | `int16` / `w` | k=0.1, [10..0x0049] | — | Tryb CWU Woda Y4 / *H.W mode Water Y4* | — |
| — | FC 3 | `460` (`0x01CC`) | `0x01CC` | `int16` / `w` | k=0.1, [0..80] | — | CWU: 4< temp. zewnętrzna <=9 / *Hot water: 4 < ambient temperature < = 9* | — |
| — | FC 3 | `461` (`0x01CD`) | `0x01CD` | `int16` / `w` | k=0.1, [0..80] | — | CWU: -3< temp. zewnętrzna <=4 / *Hot water: -3< ambient temperature < = 4* | — |
| — | FC 3 | `462` (`0x01CE`) | `0x01CE` | `int16` / `w` | k=0.1, [0..80] | — | CWU: -9< temp. zewnętrzna <=-3 / *Hot water: -9< ambient temperature < = -3* | — |
| — | FC 3 | `463` (`0x01CF`) | `0x01CF` | `int16` / `w` | k=0.1, [0..80] | — | CWU: -15< temp. zewnętrzna <=-9 / *Hot water: -15< ambient temperature < = -9* | — |
| — | FC 3 | `464` (`0x01D0`) | `0x01D0` | `int16` / `w` | k=0.1, [0..80] | — | CWU: temp. zewnętrzna <=-15 / *Hot water: ambient temperature < = -15* | — |
| — | FC 3 | `465` (`0x01D1`) | `0x01D1` | `int16` / `w` | k=0.1, [0..80] | — | CWU: 9< temp. zewnętrzna / *Hot water: 9< ambient temperature* | — |

<a id="strona-12"></a>

### Strona 12: Tryb sprężarki / wtrysk pary EVI (`Comp Mode`) (21 parametrów)

| Status | FC | Adres | Nazwa techniczna | Typ / R/W | Skala / Zakres | Jedn. | Opis (PL / EN) | Wartości (menu) |
| :---: | :---: | :---: | :--- | :---: | :--- | :---: | :--- | :--- |
| — | FC 1 | `69` (`0x0045`) | `1_0x0045` | `bool` / `w` | — | — | Enable vaporinj（Amb.0~4℃） | `0`: Enable, `1`: Disable |
| — | FC 1 | `70` (`0x0046`) | `1_0x0046` | `bool` / `w` | — | — | Enable vaporinj（Amb.5~9℃） | `0`: Enable, `1`: Disable |
| — | FC 1 | `71` (`0x0047`) | `1_0x0047` | `bool` / `w` | — | — | Enable vaporinj（Amb.10~14℃） | `0`: Enable, `1`: Disable |
| — | FC 1 | `72` (`0x0048`) | `1_0x0048` | `bool` / `w` | — | — | Enable vaporinj（Amb.15~24℃） | `0`: Enable, `1`: Disable |
| — | FC 1 | `73` (`0x0049`) | `1_0x0049` | `bool` / `w` | — | — | Enable vaporinj（Amb.25℃~） | `0`: Enable, `1`: Disable |
| — | FC 3 | `417` (`0x01A1`) | `0x01A1` | `int16` / `w` | k=0.1, [0..999] | — | Comp.speed max（Amb.0~4℃） | — |
| — | FC 3 | `418` (`0x01A2`) | `0x01A2` | `int16` / `w` | k=0.1, [0..999] | — | Comp.speed max（Amb.5~9℃） | — |
| — | FC 3 | `419` (`0x01A3`) | `0x01A3` | `int16` / `w` | k=0.1, [0..999] | — | Comp.speed max（Amb.10~14℃） | — |
| — | FC 3 | `420` (`0x01A4`) | `0x01A4` | `int16` / `w` | k=0.1, [0..999] | — | Comp.speed max（Amb.15~24℃） | — |
| — | FC 3 | `421` (`0x01A5`) | `0x01A5` | `int16` / `w` | k=0.1, [0..999] | — | Comp.speed max（Amb.25℃~） | — |
| — | FC 3 | `422` (`0x01A6`) | `0x01A6` | `uint16` / `w` | k=1, [0..100] | — | EVD startup pos.（Amb.0~4℃） | — |
| — | FC 3 | `423` (`0x01A7`) | `0x01A7` | `uint16` / `w` | k=1, [0..100] | — | EVD startup pos.（Amb.5~9℃） | — |
| — | FC 3 | `424` (`0x01A8`) | `0x01A8` | `uint16` / `w` | k=1, [0..100] | — | EVD startup pos.（Amb.10~14℃） | — |
| — | FC 3 | `425` (`0x01A9`) | `0x01A9` | `uint16` / `w` | k=1, [0..100] | — | EVD startup pos.（Amb.15~24℃） | — |
| — | FC 3 | `426` (`0x01AA`) | `0x01AA` | `uint16` / `w` | k=1, [0..100] | — | EVD startup pos.（Amb.25℃~） | — |
| — | FC 3 | `427` (`0x01AB`) | `0x01AB` | `uint16` / `w` | k=1, [0..480] | — | Comp.oil recovery action delay | — |
| — | FC 3 | `508` (`0x01FC`) | `0x01FC` | `uint16` / `w` | k=1, [0..480] | — | EVD defrost end setp（Amb.0~4℃） | — |
| — | FC 3 | `509` (`0x01FD`) | `0x01FD` | `uint16` / `w` | k=1, [0..480] | — | EVD defrost end setp（Amb.5~9℃） | — |
| — | FC 3 | `510` (`0x01FE`) | `0x01FE` | `uint16` / `w` | k=1, [0..480] | — | EVD defrost end setp（Amb.10~14℃） | — |
| — | FC 3 | `511` (`0x01FF`) | `0x01FF` | `uint16` / `w` | k=1, [0..480] | — | EVD defrost end setp（Amb.15~24℃） | — |
| — | FC 3 | `512` (`0x0200`) | `0x0200` | `uint16` / `w` | k=1, [0..480] | — | EVD defrost end setp（Amb.25℃~） | — |

