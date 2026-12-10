# Sunex Nexus Split EVI 14 (SPRSUN Carel) — Home Assistant

Lokalna integracja dla **Home Assistant (Marketplace / HACS)** oraz lekki kontener proxy **Docker (`sprsun-proxy`)** do pomp ciepła **Sunex Nexus Split EVI 14** (oraz pokrewnych jednostek **SPRSUN** ze sterownikiem **Carel CGK050V2LS** i fabrycznym modułem Wi-Fi **Elfin EW11**).

- **Zero dodatkowego sprzętu:** wykorzystuje fabryczny moduł **Elfin EW11**, który już masz w pompie.
- **Działa równolegle z aplikacją mobilną:** **Heat Pump Pro** oraz podgląd producenta/serwisu (`m2m.sprsun.com:1886`) działają w 100% bez zmian.
- **Brak brokera MQTT i `pymodbus`:** integracja komunikuje się bezpośrednio z `sprsun-proxy` po lokalnym HTTP JSON (`:8186`), a opcjonalnie udostępnia też serwer Modbus TCP (`:5020`).
- **Jedno kompletne urządzenie w HA:** automatyczny podział na *Sterowanie*, *Czujniki*, *Konfiguracja* i *Diagnostyka* oraz konfiguracja z poziomu UI (*Config Flow*).

---

## Jak to działa

```text
[Pompa Sunex / Carel] <--RS485--> [Elfin EW11] <--TCP :1886--> [sprsun-proxy (Docker)] <---> [m2m.sprsun.com:1886]
                                                                          |
                                                                          +--> HTTP :8186 (/state, /write) ---> [Home Assistant]
                                                                          +--> Modbus TCP :5020 (opcjonalnie)
```

Kontener `sprsun-proxy` przekazuje ruch pomiędzy modułem EW11 a serwerem `m2m.sprsun.com:1886`, w locie dekoduje bloki Modbus RTU do pamięci RAM i delikatnie odświeża odczyty (domyślnie co `30 s`), gdy aplikacja na telefonie jest zamknięta.

---

## Wymagania

- Pompa ciepła **Sunex Nexus Split EVI 14** / **SPRSUN** ze sterownikiem **Carel** i fabrycznym **Elfin EW11** łączącym się z `m2m.sprsun.com:1886`.
- Dowolny host z **Dockerem** w sieci lokalnej (Portainer, Dockhand, Docker Compose — obrazy `linux/amd64` oraz `linux/arm64`).
- **Home Assistant `2026.11`+** (wbudowany **Marketplace**) lub starszy HA `2024.6+` z **HACS**.

---

## Instalacja krok po kroku

### Krok 1 — Uruchom `sprsun-proxy` w Dockerze

Wklej poniższy stack w **Dockhand / Portainerze** (lub zapisz jako `docker-compose.yml` i uruchom `docker compose up -d`). Nie trzeba kopiować żadnych plików ani tworzyć wolumenów:

```yaml
services:
  sprsun-proxy:
    image: ghcr.io/cogito18/sunex-nexus-proxy:latest
    container_name: sprsun-proxy
    restart: unless-stopped
    environment:
      - TZ=Europe/Warsaw
      - UPSTREAM_HOST=m2m.sprsun.com
      - UPSTREAM_PORT=1886
      - PROXY_PORT=1886
      - MODBUS_PORT=5020
      - HTTP_PORT=8186
      - POLL_INTERVAL=30
    ports:
      - "1886:1886"
      - "5020:5020"
      - "8186:8186"
```

*(Parametr `POLL_INTERVAL=30` określa, co ile sekund proxy ma odświeżać stan pompy, gdy chmura jest bezczynna; `0` wyłącza dodatkowe odpytywanie.)*

---

### Krok 2 — Przekieruj Elfin EW11 na proxy

1. Zaloguj się w przeglądarce do panelu webowego modułu **Elfin EW11** (adres IP z Twojego routera, domyślnie `admin` / `admin`).
2. Wejdź w **Communication Settings → zakładka `netp`**.
3. Zmień **wyłącznie jedno pole**:
   - `Server`: z `m2m.sprsun.com` na adres IP hosta z Dockerem (np. `192.168.1.10`)
4. Kliknij **`Submit`**, a następnie w menu **Others** wykonaj **`Restart`**.
5. Po ok. 30 sekundach otwórz w przeglądarce:
   ```text
   http://<IP_HOSTA_DOCKER>:8186/state
   ```
   Gdy zobaczysz `"ew11_connected": true` oraz aktualne temperatury, połączenie działa. Aplikacja **Heat Pump Pro** powinna działać normalnie.

> **Ważne:** po zmianie pola `Server` w module EW11 na IP hosta z Dockerem obecność działającego kontenera `sprsun-proxy` jest **wymagana**, ponieważ cały ruch do chmury przechodzi przez niego. Jeśli kontener zostanie zatrzymany lub usunięty, aplikacja **Heat Pump Pro** (oraz podgląd producenta) przestanie działać do czasu ponownego uruchomienia kontenera lub przywrócenia `Server: m2m.sprsun.com` w EW11 (sama pompa ciepła grzeje w tym czasie normalnie).

> **Powrót do ustawień fabrycznych w 5 sekund:** wystarczy wpisać w EW11 z powrotem `Server: m2m.sprsun.com` i kliknąć `Submit` + `Restart`.

---

<!-- ha-marketplace:exclude-start -->
### Krok 3 — Zainstaluj integrację w Home Assistant (Marketplace / HACS)

#### Przez Marketplace (HA 2026.11+, zalecane)
1. Otwórz **Ustawienia → Marketplace → menu `⋮` → Niestandardowe repozytoria**.
2. Wklej URL: `https://github.com/Cogito18/ha-sunex-nexus` i wybierz kategorię **Integration**.
3. Pobierz integrację **Sunex Nexus Split EVI 14 (SPRSUN Carel)** i zrób **restart Home Assistant**.

> **Starsze wersje Home Assistant (< 2026.11):** użyj **HACS → Integracje → menu `⋮` → Niestandardowe repozytoria** z tym samym adresem URL.

#### Ręcznie (bez Marketplace / HACS)
Skopiuj folder `custom_components/sunex_nexus/` do `/config/custom_components/sunex_nexus/` w Home Assistant i zrób restart.
<!-- ha-marketplace:exclude-end -->

---

### Krok 4 — Dodaj urządzenie w Home Assistant

1. Wejdź w **Ustawienia → Urządzenia oraz usługi → Dodaj integrację**.
2. Wyszukaj **Sunex Nexus Split EVI 14 (SPRSUN Carel)**.
3. Wpisz:
   - **Adres IP / hostname** serwera z `sprsun-proxy` (np. `192.168.1.10`),
   - **Port HTTP proxy**: `8186`,
   - **Interwał odświeżania**: `10 s` (możesz go później zmienić w *Konfiguruj*).

### Gotowe przykłady w repozytorium
- [`examples/dashboard_sunex.yaml`](examples/dashboard_sunex.yaml) — gotowy widok Lovelace z 3 osobnymi kartami (*Sterowanie*, *Podgląd parametrów*, *Nastawy*).
- [`examples/ha_modbus_sunex.yaml`](examples/ha_modbus_sunex.yaml) — opcjonalna konfiguracja dla wbudowanej integracji `modbus:` w HA przez port `:5020` (jeśli nie chcesz używać integracji `sunex_nexus`).

---

## Dostępne encje

> **Domyślnie wyłączone encje:** aby nie zaśmiecać widoku urządzenia ani bazy Recordera, zaawansowane encje chłodnicze, diagnostyczne oraz nastawy instalatorskie oznaczone poniżej jako *(domyślnie wyłączona/wyłączone)* startują jako wyłączone w rejestrze encji HA (`entity_registry_enabled_default=False`). Każdą z nich możesz włączyć jednym kliknięciem na karcie urządzenia w Home Assistant *(istniejące instalacje zachowują swój dotychczasowy stan encji)*.

### Sterowanie
| Encja | Typ | Rejestr | Opis |
| :--- | :--- | :---: | :--- |
| **Pompa ciepła** | `switch` | `Coil 40` | Włączenie / wyłączenie pompy (Standby) |
| **Tryb pracy** | `select` | `H[0]` | `0`: Chłodzenie, `1`: Grzanie, `2`: CWU, `3`: CWU + Chłodzenie, `4`: CWU + Grzanie |
| **Tryb wentylatora** | `select` | `H[12]` | `0`: Turbo, `1`: Cichy, `2`: EKO, `3`: HI-COP |
| **Sterylizacja CWU** | `switch` | `Coil 109` | Jednorazowe uruchomienie / zatrzymanie dezynfekcji termicznej |
| **Reset alarmu** | `button` | `Coil 41` | Kasowanie aktywnego alarmu (`AlrmResByBms`) |
| **Odszranianie ręczne** *(domyślnie wyłączona)* | `button` | `Coil 105` | Ręczne wyzwolenie cyklu odszraniania |
| **CWU** | `climate` | `H[3]` / `H[195]` | Termostat CWU (`35–55 °C`) |

### Podgląd parametrów (Czujniki i czujniki binarne)
| Kategoria | Encje |
| :--- | :--- |
| **Status i alarmy** | **Włączone domyślnie:** Status jednostki (`H[217]` — Włączona, Alarm, Ochrona przed zamarzaniem, Sterylizacja itd.), Aktualny tryb (`H[215]` — Chłodzenie / Grzanie / CWU), Alarm (`binary_sensor` z aktywnymi kodami `DI 13..239`), Aktywne alarmy (`sensor` tekstowy z listą kodów `ALxxx`) |
| **Temperatury CO / CWU** | Powrót CO (`H[188]`), Zasilanie CO (`H[189]`), ΔT CO (`Zasilanie − Powrót`), Zadana pogodowa CO (`H[488]`), CWU (`H[195]`), Temperatura zewnętrzna (`H[190]`) |
| **Obieg chłodniczy** *(domyślnie wyłączone)* | Tłoczenie sprężarki (`H[191]`), Ssanie (`H[192]`), Parownik (`H[196]`), Temp. nasycenia parowania (`H[206]`), Przegrzanie na sprężaniu (`H[208]`), Przegrzanie na ssaniu (`H[211]`), Ciśnienie tłoczenia (`H[193]`), Ciśnienie ssania (`H[194]`) |
| **Falownik Power+ i osprzęt** | **Włączone domyślnie:** Moc sprężarki w kW (`H[333]`), Prędkość w Hz (`H[205]`), Pompa obiegowa PWM w % (`H[198]`)<br>**Domyślnie wyłączone:** Napięcie silnika w V (`H[334]`), Prąd sprężarki w A (`H[335]`), Żądana wydajność w % (`H[203]`), Wydajność w % (`H[204]`), Wentylator PWM w % (`H[197]`), Wentylator 1/2 zadane w rpm (`H[199]`, `H[201]`), Wentylator 1/2 w rpm (`H[200]`, `H[202]`) |
| **Stany binarne** | **Włączone domyślnie:** Praca sprężarki (`DI 179`), Pompa obiegowa (`DI 178`), Wentylator (`DI 180`), Odszranianie (`DI 237`), Zawór 3D: CO (`DI 11`), Grzałka elektryczna (`DI 12`), Grzałka obudowy (`DI 9`)<br>**Domyślnie wyłączone:** Grzałka karteru (`DI 10`), Przepływ wody (`not DI 1`), Jednostka WŁ/WYŁ (`DI 0`), Zawór 4D (`DI 7`), Wejście SG-Ready (`not DI 4`), Wejście EVU (`not DI 187`) |

### Nastawy (Konfiguracja)
| Encja | Rejestr | Zakres / Opcje | Domyślnie |
| :--- | :---: | :--- | :---: |
| **Krzywa CO: `-15°C` / `-5°C` / `+7°C` / `+18°C`** | `H[291]`, `H[292]`, `H[293]`, `H[337]` | `20–55 °C` (krok `0,5 °C`) | Włączone |
| **Krzywa CO: punkty `X1–X4` (temp. zewn.)** | `H[280]–H[283]` | `-30..35 °C` (krok `0,5 °C`) | Włączone |
| **Krzywa CWU: `0°C` / `+10°C` / `+20°C` / `+30°C`** | `H[294]`, `H[295]`, `H[296]`, `H[338]` | `35–55 °C` (krok `0,5 °C`) | Włączone |
| **Krzywa CWU: punkty `X1–X4` (temp. zewn.)** | `H[284]–H[287]` | `-30..40 °C` (krok `0,5 °C`) | Włączone |
| **Krzywa chłodzenia: `X1–X4` / `Y1–Y4`** | `H[276]–H[279]`, `H[336]`, `H[288]–H[290]` | `0–50 °C` / `7–30 °C` (krok `0,5 °C`) | Wyłączone |
| **Limit maks. CO** | `H[1]` | `25–60 °C` (krok `1 °C`) | Wyłączona |
| **Nastawa chłodzenia** | `H[2]` | `7–30 °C` (krok `0,5 °C`) | Wyłączona |
| **Histereza start / stop CO** | `H[6]`, `H[7]` | `1–15 °C` / `0–10 °C` (krok `0,5 °C`) | Wyłączone |
| **Histereza start / stop CWU** | `H[4]`, `H[5]` | `1–15 °C` / `0–10 °C` (krok `0,5 °C`) | Wyłączone |
| **Delta temp. pompy obiegowej** | `H[15]` | `2–15 °C` (krok `0,5 °C`) | Wyłączona |
| **Tryb pompy obiegowej** | `H[11]` | Zawsze / Na żądanie / Interwał | Wyłączona |
| **Grzałka wspomagająca** | `H[323]` | Wyłączona / CWU / Grzanie / CWU + Grzanie / Osobno | Wyłączona |
| **Temp. załączenia grzałki** | `H[14]` | `-25..15 °C` (krok `1 °C`) | Wyłączona |
| **Opóźnienie załączenia grzałki** | `H[13]` | `0–120 min` (krok `1 min`) | Wyłączona |
| **Regulator PID: `Kp` / `Ti` / `Td`** | `H[8]`, `H[9]`, `H[10]` | `0,5–50 °C` / `0–999 s` | Wyłączone |
| **Auto grzanie/chłodz.: przełącznik / Temp. zewn. / Histereza** | `Coil 52`, `H[297]`, `H[298]` | WŁ/WYŁ, `5–40 °C`, `0,5–15 °C` | Wyłączone |
| **Harmonogram tygodniowy / godz.-temp.** | `Coil 38`, `Coil 39` | WŁ/WYŁ wbudowanych harmonogramów Carel | Wyłączone |
| **Harmonogram sterylizacji (dzień, start, koniec, temp.)** | `H[473]`, `H[474]–H[477]`, `H[471..472]` | Pn–Nd, `00:00–23:59`, `30–70 °C` (`float32`) | Wyłączone |

### Diagnostyka
- **Włączona domyślnie:** **Połączenie EW11** (`binary_sensor`).
- **Domyślnie wyłączone:** **Zawór EEV 1** w krokach (`H[207]`), **Status EEV** (`H[209]`), **Zabezpieczenie EEV** (`H[210]`), **Wiek danych** (`s`), **Odebrane ramki**.

Pełna mapa wszystkich 813 rejestrów Carel znajduje się w [`docs/carel_registers.md`](docs/carel_registers.md).

---

## Wskazówki i rozwiązywanie problemów

- **Zmiana trybu pracy (`H[0]`):** część wersji oprogramowania Carel wymaga, aby przed zmianą trybu pracy jednostka była przełączona w stan wyłączenia (**Pompa ciepła = OFF**).
- **Bezpieczeństwo EW11:** w panelu EW11 w zakładce **System Settings** warto wyłączyć nieużywany serwer **Telnet** (`Enable: OFF`, port `23`) oraz ustawić własne hasło administratora.
- **Własne modyfikacje / dodatkowe rejestry:** kontener `sprsun-proxy` wypisuje w logach (`docker logs -f sprsun-proxy`) każde zdarzenie `[CLOUD WRITE]` z aplikacji mobilnej oraz każdą zmianę bitów `[IO DIFF]` / `[COIL DIFF]`, co pozwala łatwo zidentyfikować dodatkowe parametry konkretnej wersji firmware.
- **Wypis `Konvert WYŁ.` w Heat Pump Pro:** upewnij się, że używasz obrazu `sprsun-proxy` w aktualnej wersji (dzieli on ramki do chmury na fragmenty max `512 B` zgodnie z buforem EW11) oraz odczekaj ok. `60 s` po restarcie EW11 na wygaśnięcie starej sesji TCP po stronie chmury.

---

## Quick Start (English)

1. Run `ghcr.io/cogito18/sunex-nexus-proxy:latest` on any Docker host exposing ports `1886`, `5020`, and `8186`.
2. In your factory **Elfin EW11** (`Communication Settings → netp`), change `Server` from `m2m.sprsun.com` to your Docker host LAN IP and restart EW11. The **Heat Pump Pro** mobile app keeps working transparently (note: the `sprsun-proxy` container must remain running, otherwise **Heat Pump Pro** will lose cloud connectivity until the container is restored or `Server` is reverted to `m2m.sprsun.com`).
3. Add `https://github.com/Cogito18/ha-sunex-nexus` in **Settings → Marketplace → Custom repositories** *(or HACS on HA < 2026.11)* with category *Integration*, install **Sunex Nexus Split EVI 14**, restart Home Assistant, and add the integration via UI using `<DOCKER_HOST_IP>:8186`.

License: [MIT](LICENSE)
