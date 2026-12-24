#pragma once
#include <cstdint>

struct SBestModifyUiV1
{
	void *m_pContext;
	void (*m_pDrawRect)(void *pContext, float x, float y, float w, float h, float r, float g, float b, float a);
	void (*m_pDrawText)(void *pContext, float x, float y, float size, const char *pText);
	bool (*m_pButton)(void *pContext, uint32_t Id, const char *pText, float x, float y, float w, float h);
	bool m_F10Pressed;
	float m_ScreenWidth;
	float m_ScreenHeight;
};

struct SBestModifyPluginV1
{
	uint32_t m_ApiVersion;
	void (*m_pRender)(const SBestModifyUiV1 *pUi);
};

using FBestModifyGetApi = const SBestModifyPluginV1 *(*)();
