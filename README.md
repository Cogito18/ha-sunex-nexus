# Sunex Nexus Split EVI 14 (SPRSUN / Carel) — Home Assistant Integration

Natywna integracja Home Assistant (zgodna z **HACS**) oraz przezroczysty kontener proxy `sprsun-proxy` dla pomp ciepła **Sunex Nexus Split EVI 14 / SPRSUN** ze sterownikiem **Carel CGK050V2LS** i fabrycznym modułem Wi-Fi **Elfin EW11** (`m2m.sprsun.com:1886`).

A native Home Assistant HACS integration and transparent TCP proxy for **Sunex Nexus Split EVI 14 / SPRSUN** heat pumps equipped with a **Carel CGK050V2LS** controller and factory **Elfin EW11** module.

---

## Jak to działa / Architecture

```text
[Pompa Sunex / Carel] <--RS485--> [Elfin EW11] <--TCP :1886 (max 512 B)--> [sprsun-proxy (Docker)] <---> [m2m.sprsun.com:1886]
                                                                                     |
                                                                                     +--> HTTP :8186 (/state, /write) ---> [Home Assistant (sunex_nexus)]
                                                                                     +--> Modbus TCP :5020 (opcjonalnie)
```

- **Zero ingerencji w chmurę producenta:** aplikacja **Heat Pump Pro** i podgląd serwisowy działają bez zmian.
- **Brak dodatkowych zależności (`pymodbus` / MQTT):** integracja `sunex_nexus` komunikuje się lokalnie przez wbudowane `aiohttp` (`GET /state`, `POST /write`).
- **Pełne urządzenie w Home Assistant:** jedno urządzenie z podziałem na *Sterowanie*, *Czujniki*, *Konfiguracja* i *Diagnostyka*, dodawane przez UI (*Config Flow*).

---

## 1. Uruchomienie proxy (Docker / Dockhand z GHCR)

1. Po wypchnięciu repozytorium na GitHuba zakładka **Actions** automatycznie zbuduje wieloarchitekturowy obraz (`linux/amd64`, `linux/arm64`) w **GitHub Container Registry (GHCR)**: `ghcr.io/cogito18/sunex-nexus-proxy:latest`.
2. Po pierwszym buildzie wejdź w **Packages → `sunex-nexus-proxy` → Package settings → Change visibility → Public** (dzięki temu Dockhand pobierze obraz bez logowania).
3. W **Dockhand** (lub Docker Compose) uruchom zawartość pliku `proxy/docker-compose.yml` — **bez ręcznego kopiowania plików i bez wolumenów**.
4. W panelu webowym **Elfin EW11** (`Communication Settings → netp`) zmień pole **Server** z `m2m.sprsun.com` na adres IP hosta Docker (np. `192.168.1.10`), zapisz (`Submit`) i wykonaj `Restart`.
5. Sprawdź w przeglądarce: `http://<IP_HOSTA_DOCKER>:8186/state` — po ok. 30 s zobaczysz `"ew11_connected": true` oraz bieżące parametry pompy.

*(Alternatywnie, jeśli wolisz uruchamiać lokalny skrypt bez obrazu GHCR, zamontuj `proxy/sprsun_proxy.py` w kontenerze `python:3.12-alpine` zgodnie z komentarzem w `proxy/docker-compose.yml`.)*

---

## 2. Instalacja integracji w Home Assistant (HACS)

### Przez HACS (Custom repository)
1. Otwórz **HACS → Integracje → menu `⋮` → Niestandardowe repozytoria (Custom repositories)**.
2. Wklej URL repozytorium (`https://github.com/Cogito18/ha-sunex-nexus`) i wybierz kategorię **Integration**.
3. Zainstaluj **Sunex Nexus Split EVI 14 (SPRSUN Carel)** i zrób restart Home Assistant.

### Ręcznie
Skopiuj katalog `custom_components/sunex_nexus/` do `/config/custom_components/sunex_nexus/` w Home Assistant i zrób restart.

*(Opcjonalnie: jeśli zamiast integracji wolisz czysty Modbus YAML w HA przez port `:5020`, gotowy przykład znajdziesz w `examples/ha_modbus_sunex.yaml`.)*

### Dodanie urządzenia w UI
1. **Ustawienia → Urządzenia oraz usługi → Dodaj integrację → Sunex Nexus Split EVI 14 (SPRSUN Carel)**.
2. Podaj adres IP hosta Docker z kontenerem `sprsun-proxy` oraz port `8186` (domyślnie odświeżanie co `10 s`).

---

## Encje / Entities

- **Czujniki (Sensors):** Powrót CO, Zasilanie CO, ΔT CO, Temperatura zewnętrzna, CWU, Tłoczenie sprężarki, Ssanie, Parownik, Zadana pogodowa CO, Ciśnienie tłoczenia, Ciśnienie ssania, Moc sprężarki (`kW`), Napięcie silnika (`V`), Prąd sprężarki (`A`), Wydajność sprężarki (`%`), Prędkość sprężarki (`Hz`), Wentylator 1 (`rpm`), Wentylator 2 (`rpm`), Pompa obiegowa PWM (`%`).
- **Czujniki binarne (Binary Sensors):** Praca sprężarki, Zawór 3D: CO, Grzałka karteru, Przepływ wody, Połączenie EW11 *(diagnostyka)*.
- **Sterowanie (Controls):** Przełącznik Pompa ciepła (`Coil 40`), Wybór Tryb pracy (`0`–`4`, `H[0]`), Przełącznik Sterylizacja CWU (`Coil 109`), Termostat CWU (`35–55 °C`, `H[3]`).
- **Konfiguracja (Config Numbers):** 4 punkty krzywej pogodowej CO (`-15 / -5 / +7 / +18 °C`), 4 punkty krzywej CWU (`0 / +10 / +20 / +30 °C`) oraz Limit maks. CO (`H[1]`).
- **Diagnostyka (Diagnostics):** Otwarcie EEV 1/2 (kroki), Wiek danych (`s`), Odebrane ramki.
