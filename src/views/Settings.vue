<template>
  <div class="page page--no-tabbar settings-page">
    <van-nav-bar :title="$t('settings.title')" left-arrow fixed @click-left="onClickLeft" />

    <van-cell-group inset :title="$t('settings.personalization')" class="settings-group">
      <van-cell
        :title="$t('settings.themeCustomization')"
        icon="brush-o"
        is-link
        @click="showThemePopup = true"
      />
      <van-cell
        :title="$t('settings.languageSettings')"
        icon="font-o"
        is-link
        @click="showLanguagePopup = true"
      />
    </van-cell-group>

    <van-cell-group inset :title="$t('settings.account')" class="settings-group">
      <van-cell :title="$t('settings.privacySettings')" icon="shield-o" is-link />
      <van-cell :title="$t('settings.notificationSettings')" icon="bell" is-link />
      <van-cell :title="$t('settings.aboutUs')" icon="info-o" is-link />
    </van-cell-group>

    <!-- 主题选择 -->
    <van-popup v-model:show="showThemePopup" position="bottom" round :style="{ height: '42%' }">
      <div class="popup-title">{{ $t('settings.selectTheme') }}</div>

      <div class="theme-list">
        <div
          v-for="theme in themeList"
          :key="theme.id"
          class="theme-item"
          :class="{ active: currentTheme === theme.id }"
          @click="changeTheme(theme.id)"
        >
          <div class="theme-color" :style="{ backgroundColor: theme.primaryColor }">
            <van-icon v-if="currentTheme === theme.id" name="success" />
          </div>
          <div class="theme-name">{{ theme.name }}</div>
        </div>
      </div>
    </van-popup>

    <!-- 语言选择 -->
    <van-popup
      v-model:show="showLanguagePopup"
      position="bottom"
      round
      :style="{ height: '42%' }"
    >
      <div class="popup-title">{{ $t('settings.selectLanguage') }}</div>

      <van-radio-group v-model="currentLanguage">
        <van-cell-group inset>
          <van-cell
            v-for="lang in languageOptions"
            :key="lang.value"
            :title="lang.label"
            clickable
            :class="{ 'language-active': currentLanguage === lang.value }"
            @click="currentLanguage = lang.value"
          >
            <template #right-icon>
              <van-radio :name="lang.value" />
            </template>
          </van-cell>
        </van-cell-group>
      </van-radio-group>

      <div class="popup-footer">
        <van-button round type="primary" block @click="changeLanguage">
          {{ $t('common.confirm') }}
        </van-button>
      </div>
    </van-popup>
  </div>
</template>

<script setup>
import { computed, ref } from 'vue'
import { useRouter } from 'vue-router'
import { showToast } from 'vant'
import { useI18n } from 'vue-i18n'
import { useThemeStore } from '../store/theme'
import { useLanguageStore } from '../store/language'

const router = useRouter()
const themeStore = useThemeStore()
const languageStore = useLanguageStore()
const { t, locale } = useI18n()

const onClickLeft = () => router.back()

// ---------- 主题 ----------
const showThemePopup = ref(false)
const themeList = computed(() => themeStore.getAllThemes)
const currentTheme = computed(() => themeStore.getCurrentTheme)

const changeTheme = (themeId) => {
  themeStore.setTheme(themeId)
  showToast(t('settings.themeChanged'))
  showThemePopup.value = false
}

// ---------- 语言 ----------
const showLanguagePopup = ref(false)
const currentLanguage = ref(languageStore.getCurrentLanguage)
const languageOptions = [
  { label: '简体中文', value: 'zh-CN' },
  { label: 'English', value: 'en-US' },
]

const changeLanguage = () => {
  languageStore.setLanguage(currentLanguage.value)
  locale.value = currentLanguage.value
  showLanguagePopup.value = false
  showToast(t('settings.languageChanged'))
  window.location.reload()
}
</script>

<style scoped>
.settings-page {
  padding-bottom: calc(var(--safe-area-inset-bottom) + 16px);
}

.settings-group {
  margin: var(--space-md) var(--space-md) 0;
  border-radius: var(--radius-lg);
  overflow: hidden;
  box-shadow: var(--shadow-card);
}

.settings-group :deep(.van-cell-group__title) {
  padding: var(--space-lg) var(--space-sm) var(--space-sm);
  font-size: var(--font-sm);
  color: var(--text-secondary);
}

.settings-group :deep(.van-cell__left-icon) {
  margin-right: 10px;
  color: var(--text-secondary);
}

/* ---------- 弹层通用 ---------- */
.popup-title {
  position: relative;
  padding: 16px;
  text-align: center;
  font-size: var(--font-lg);
  font-weight: 600;
  color: var(--text-primary);
  border-bottom: 0.5px solid var(--divider-color);
}

/* ---------- 主题色块 ---------- */
.theme-list {
  display: flex;
  flex-wrap: wrap;
  padding: 20px 16px;
}

.theme-item {
  width: 25%;
  display: flex;
  flex-direction: column;
  align-items: center;
  margin-bottom: 18px;
  cursor: pointer;
}

.theme-color {
  display: flex;
  align-items: center;
  justify-content: center;
  width: 42px;
  height: 42px;
  margin-bottom: 8px;
  border-radius: 50%;
  color: #fff;
  font-size: 20px;
  border: 2px solid transparent;
  transition: transform 0.16s ease;
}

.theme-item.active .theme-color {
  border-color: var(--brand-color);
  transform: scale(1.06);
  box-shadow: 0 4px 12px var(--brand-color-weak);
}

.theme-name {
  font-size: var(--font-sm);
  color: var(--text-regular);
}

/* ---------- 语言 ---------- */
.language-active {
  background: var(--divider-color);
}

.popup-footer {
  position: absolute;
  bottom: 0;
  left: 0;
  right: 0;
  padding: 16px;
  padding-bottom: calc(16px + var(--safe-area-inset-bottom));
  background: var(--bg-card);
}
</style>
