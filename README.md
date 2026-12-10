# Folio Windows

Windows x64용 파일 관리 앱 Folio의 설치 파일을 배포합니다.

- [최신 Folio-Setup.exe 다운로드](https://github.com/elleena3/folio-releases/releases/latest/download/Folio-Setup.exe)
- [릴리스 목록](https://github.com/elleena3/folio-releases/releases)

## 설치 오류와 복구 방법

Folio를 제거한 뒤에도 **이미 설치되어 있습니다** 또는 **설치를 계속할 수 없습니다**라는 메시지가 뜰 수 있습니다. 예전 설치 프로그램은 실행 파일이 없어도 `%LOCALAPPDATA%\FolioDesktop`에 빈 `current` 폴더가 남아 있으면 복구 창을 띄웠습니다. 다른 프로그램이 그 폴더를 사용 중이면 복구도 실패할 수 있습니다.

확인된 사례에서는 Windows가 Adobe Acrobat의 보조 프로그램인 `AcroTray.exe`를 폴더 사용 주체로 표시했습니다. 같은 PC에서 AcroTray를 강제 종료한 직후 Bluetooth 연결이 끊겼습니다. 두 현상의 인과관계는 확인되지 않았습니다. 폴더 사용 중 오류가 나오면 작업을 저장하고 PC를 다시 시작하는 방법을 사용하세요.

1. 최신 설치 파일을 내려받고 열어 둔 작업을 저장한 뒤 PC를 다시 시작하세요. [최신 Folio-Setup.exe 다운로드](https://github.com/elleena3/folio-releases/releases/latest/download/Folio-Setup.exe)
2. 재시작 후 PDF나 Folio를 열기 전에 설치 파일을 실행하세요. **0.2.61 이상**은 빈 `current` 폴더만 남아 있으면 정리한 뒤 새로 설치합니다.
3. 기존 폴더를 정리할 수 없어 새 폴더에 설치할지 묻는 창이 뜨면 **예**를 선택하세요. 설치가 끝나면 시작 메뉴의 **Folio**를 열어 버전을 확인하세요.

설정과 즐겨찾기는 `%LOCALAPPDATA%\Folio`에 저장됩니다. 설치 후 이 사용자 데이터 폴더에서 기존 설정을 읽습니다.

설치 오류가 계속되면 탐색기 주소창에 `%LOCALAPPDATA%\velopack`을 입력하고, `velopack.log`의 마지막 `ERROR` 줄을 확인해 주세요. 설치가 멈춘 단계를 찾는 데 사용할 수 있습니다.
