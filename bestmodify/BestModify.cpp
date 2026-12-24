#include "BestModifyApi.h"

namespace
{
bool gs_MenuOpen = false;
bool gs_ShowStatus = true;

void Render(const SBestModifyUiV1 *pUi)
{
	if(!pUi || !pUi->m_pDrawRect || !pUi->m_pDrawText || !pUi->m_pButton)
		return;

	if(pUi->m_F10Pressed)
		gs_MenuOpen = !gs_MenuOpen;

	if(gs_ShowStatus)
	{
		pUi->m_pDrawRect(pUi->m_pContext, 18.0f, 18.0f, 230.0f, 30.0f, 0.04f, 0.06f, 0.09f, 0.88f);
		pUi->m_pDrawText(pUi->m_pContext, 28.0f, 23.0f, 15.0f, "BestModify 1.0  |  DDNet 20.4");
	}

	if(!gs_MenuOpen)
		return;

	const float W = 300.0f;
	const float H = 190.0f;
	const float X = (pUi->m_ScreenWidth - W) * 0.5f;
	const float Y = (pUi->m_ScreenHeight - H) * 0.5f;

	pUi->m_pDrawRect(pUi->m_pContext, X, Y, W, H, 0.035f, 0.045f, 0.065f, 0.96f);
	pUi->m_pDrawRect(pUi->m_pContext, X, Y, W, 34.0f, 0.10f, 0.28f, 0.48f, 1.0f);
	pUi->m_pDrawText(pUi->m_pContext, X + 14.0f, Y + 8.0f, 18.0f, "BestModify");

	if(pUi->m_pButton(pUi->m_pContext, 1, gs_ShowStatus ? "Status overlay: ON" : "Status overlay: OFF", X + 18.0f, Y + 54.0f, W - 36.0f, 34.0f))
		gs_ShowStatus = !gs_ShowStatus;

	pUi->m_pDrawText(pUi->m_pContext, X + 18.0f, Y + 104.0f, 13.0f, "F10 - show/hide menu");
	if(pUi->m_pButton(pUi->m_pContext, 2, "Close", X + 18.0f, Y + 140.0f, W - 36.0f, 32.0f))
		gs_MenuOpen = false;
}

const SBestModifyPluginV1 gs_Api = {1, Render};
}

#if defined(_WIN32)
#define BESTMODIFY_EXPORT extern "C" __declspec(dllexport)
#else
#define BESTMODIFY_EXPORT extern "C" __attribute__((visibility("default")))
#endif

BESTMODIFY_EXPORT const SBestModifyPluginV1 *BestModify_GetApi()
{
	return &gs_Api;
}
