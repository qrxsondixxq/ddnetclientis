from pathlib import Path
import shutil
import sys

root = Path(sys.argv[1])
src = root / "src/game/client/gameclient.cpp"
hdr = root / "src/game/client/gameclient.h"
cmake = root / "CMakeLists.txt"
plugin_src = Path(__file__).resolve().parent

def replace_once(path, old, new):
    text = path.read_text(encoding="utf-8")
    if new in text:
        return
    if old not in text:
        raise RuntimeError(f"Patch anchor not found in {path}: {old[:100]!r}")
    path.write_text(text.replace(old, new, 1), encoding="utf-8")

# Place the plugin source and ABI header inside the checked-out DDNet tree.
(root / "bestmodify").mkdir(parents=True, exist_ok=True)
shutil.copy2(plugin_src / "BestModify.cpp", root / "bestmodify" / "BestModify.cpp")
shutil.copy2(plugin_src / "BestModifyApi.h", root / "bestmodify" / "BestModifyApi.h")
shutil.copy2(plugin_src / "BestModifyApi.h", root / "src/game/client/BestModifyApi.h")

replace_once(hdr, '#include "render.h"', '#include "render.h"\n#include "BestModifyApi.h"')
replace_once(
    hdr,
    'private:\n\tstd::vector<class CComponent *> m_vpAll;',
    'private:\n\tvoid *m_pBestModifyModule = nullptr;\n\tconst SBestModifyPluginV1 *m_pBestModifyApi = nullptr;\n\tvoid BestModifyInit();\n\tvoid BestModifyRender();\n\tvoid BestModifyShutdown();\n\tstd::vector<class CComponent *> m_vpAll;'
)

replace_once(
    src,
    '#include "gameclient.h"\n\n#if defined(CONF_FAMILY_WINDOWS)\n#define WIN32_LEAN_AND_MEAN\n#define NOMINMAX\n#include <windows.h>\n#include <cwchar>\n#endif\n',
    '#include "gameclient.h"\n'
)

methods = r'''
#if defined(CONF_FAMILY_WINDOWS)
#include <windows.h>
#include <cwchar>
#endif

namespace
{
void BestModifyDrawRect(void *pContext, float x, float y, float w, float h, float r, float g, float b, float a)
{
	auto *pClient = static_cast<CGameClient *>(pContext);
	pClient->Graphics()->DrawRect(x, y, w, h, ColorRGBA(r, g, b, a), IGraphics::CORNER_ALL, 4.0f);
}

void BestModifyDrawText(void *pContext, float x, float y, float Size, const char *pText)
{
	auto *pClient = static_cast<CGameClient *>(pContext);
	CUIRect Rect;
	Rect.x = x;
	Rect.y = y;
	Rect.w = 600.0f;
	Rect.h = Size * 1.6f;
	pClient->Ui()->DoLabel(&Rect, pText, Size, TEXTALIGN_ML);
}

bool BestModifyButton(void *pContext, uint32_t Id, const char *pText, float x, float y, float w, float h)
{
	auto *pClient = static_cast<CGameClient *>(pContext);
	CUIRect Rect;
	Rect.x = x;
	Rect.y = y;
	Rect.w = w;
	Rect.h = h;
	const bool Hovered = pClient->Ui()->MouseInside(&Rect);
	pClient->Graphics()->DrawRect(x, y, w, h,
		Hovered ? ColorRGBA(0.16f, 0.34f, 0.52f, 1.0f) : ColorRGBA(0.10f, 0.16f, 0.23f, 1.0f),
		IGraphics::CORNER_ALL, 3.0f);
	const bool Clicked = pClient->Ui()->DoButtonLogic(reinterpret_cast<const void *>(static_cast<uintptr_t>(Id)), 0, &Rect, BUTTONFLAG_LEFT) != 0;
	pClient->Ui()->DoLabel(&Rect, pText, 14.0f, TEXTALIGN_MC);
	return Clicked;
}
}

void CGameClient::BestModifyInit()
{
#if defined(CONF_FAMILY_WINDOWS)
	wchar_t aPath[MAX_PATH] = {};
	const DWORD Length = GetModuleFileNameW(nullptr, aPath, MAX_PATH);
	if(Length == 0 || Length >= MAX_PATH)
		return;
	wchar_t *pSlash = wcsrchr(aPath, L'\\');
	if(!pSlash)
		return;
	pSlash[1] = 0;
	if(wcslen(aPath) + 16 >= MAX_PATH)
		return;
	wcscat_s(aPath, MAX_PATH, L"BestModify.dll");
	HMODULE hModule = LoadLibraryW(aPath);
	if(!hModule)
		return;
	auto pGetApi = reinterpret_cast<FBestModifyGetApi>(GetProcAddress(hModule, "BestModify_GetApi"));
	if(!pGetApi)
	{
		FreeLibrary(hModule);
		return;
	}
	const SBestModifyPluginV1 *pApi = pGetApi();
	if(!pApi || pApi->m_ApiVersion != 1 || !pApi->m_pRender)
	{
		FreeLibrary(hModule);
		return;
	}
	m_pBestModifyModule = hModule;
	m_pBestModifyApi = pApi;
#endif
}

void CGameClient::BestModifyRender()
{
#if defined(CONF_FAMILY_WINDOWS)
	if(!m_pBestModifyApi || !m_pBestModifyApi->m_pRender)
		return;
	const CUIRect *pScreen = Ui()->Screen();
	SBestModifyUiV1 UiApi{};
	UiApi.m_pContext = this;
	UiApi.m_pDrawRect = BestModifyDrawRect;
	UiApi.m_pDrawText = BestModifyDrawText;
	UiApi.m_pButton = BestModifyButton;
	UiApi.m_F10Pressed = Input()->KeyPress(KEY_F10);
	UiApi.m_ScreenWidth = pScreen->w;
	UiApi.m_ScreenHeight = pScreen->h;
	m_pBestModifyApi->m_pRender(&UiApi);
#endif
}

void CGameClient::BestModifyShutdown()
{
#if defined(CONF_FAMILY_WINDOWS)
	if(m_pBestModifyModule)
		FreeLibrary(static_cast<HMODULE>(m_pBestModifyModule));
#endif
	m_pBestModifyModule = nullptr;
	m_pBestModifyApi = nullptr;
}

'''
replace_once(src, 'void CGameClient::OnInit()\n{', methods + 'void CGameClient::OnInit()\n{')
replace_once(src, '\tm_Menus.FinishLoading();\n', '\tm_Menus.FinishLoading();\n\tBestModifyInit();\n')
replace_once(src, '\tfor(auto &pComponent : m_vpAll)\n\t\tpComponent->OnRender();\n\tUi()->OnRenderTooltip();',
             '\tfor(auto &pComponent : m_vpAll)\n\t\tpComponent->OnRender();\n\tBestModifyRender();\n\tUi()->OnRenderTooltip();')
replace_once(src, 'void CGameClient::OnShutdown()\n{\n\tfor(auto &pComponent : m_vpAll)\n\t\tpComponent->OnShutdown();',
             'void CGameClient::OnShutdown()\n{\n\tfor(auto &pComponent : m_vpAll)\n\t\tpComponent->OnShutdown();\n\tBestModifyShutdown();')

cmake_anchor = '  target_link_libraries(game-client ${LIBS_CLIENT})'
cmake_add = '''  target_link_libraries(game-client ${LIBS_CLIENT})

  if(TARGET_OS STREQUAL "windows")
    add_library(BestModify SHARED ${PROJECT_SOURCE_DIR}/bestmodify/BestModify.cpp)
    target_include_directories(BestModify PRIVATE ${PROJECT_SOURCE_DIR}/bestmodify)
    set_target_properties(BestModify PROPERTIES OUTPUT_NAME "BestModify")
    add_dependencies(game-client BestModify)
    add_custom_command(TARGET game-client POST_BUILD
      COMMAND ${CMAKE_COMMAND} -E copy_if_different
        "$<TARGET_FILE:BestModify>"
        "$<TARGET_FILE_DIR:game-client>/BestModify.dll"
    )
  endif()'''
replace_once(cmake, cmake_anchor, cmake_add)

print("BestModify plugin patch applied.")
