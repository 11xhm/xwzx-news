<template>
  <div class="page my-page">
    <van-nav-bar :title="$t('my.title')" fixed class="my-nav" />

    <!-- 用户卡片 -->
    <section
      class="profile-card"
      :class="{ 'profile-card--guest': !isLogin }"
      @click="goToProfile"
    >
      <van-image round width="64" height="64" :src="avatar" class="profile-avatar" />

      <div class="profile-info">
        <div class="profile-name">
          {{ isLogin ? userInfo?.username : $t('my.notLoggedIn') }}
        </div>
        <div class="profile-bio">
          {{ isLogin ? userBio : '登录后同步收藏与浏览记录' }}
        </div>
      </div>

      <van-icon v-if="isLogin" name="arrow" class="profile-arrow" />
    </section>

    <!-- 未登录时的入口 -->
    <div v-if="!isLogin" class="guest-actions">
      <van-button round block type="primary" @click="goToLogin">
        {{ $t('my.goToLogin') }}
      </van-button>
      <van-button round block plain class="guest-secondary" @click="goToRegister">
        {{ $t('my.goToRegister') }}
      </van-button>
    </div>

    <!-- 功能菜单 -->
    <van-cell-group inset class="menu-group">
      <van-cell :title="$t('my.myFavorite')" icon="star-o" is-link @click="goToFavorite" />
      <van-cell :title="$t('my.browsingHistory')" icon="clock-o" is-link @click="goToHistory" />
      <van-cell :title="$t('my.notifications')" icon="bell" is-link />
      <van-cell :title="$t('my.settings')" icon="setting-o" is-link @click="goToSettings" />
    </van-cell-group>

    <van-cell-group v-if="isLogin" inset class="menu-group menu-group--danger">
      <van-cell :title="$t('my.logout')" icon="cross" @click="handleLogout" />
    </van-cell-group>

    <tab-bar />
  </div>
</template>

<script setup>
import { computed, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { useI18n } from 'vue-i18n'
import { showDialog, showToast } from 'vant'
import TabBar from '../components/TabBar.vue'
import { useUserStore } from '../store/user'

const userStore = useUserStore()
const router = useRouter()
const { t } = useI18n()

const userInfo = computed(() => userStore.userInfo)
const isLogin = computed(() => userStore.getLoginStatus)
const userBio = computed(() => userStore.getUserBio || t('profile.bio'))
const avatar = computed(
  () => userInfo.value?.avatar || 'https://fastly.jsdelivr.net/npm/@vant/assets/cat.jpeg'
)

const goToLogin = () => router.push('/login')
const goToRegister = () => router.push('/register')

const goToProfile = () => {
  if (isLogin.value) router.push('/profile')
}

const requireLogin = (path) => {
  if (isLogin.value) {
    router.push(path)
  } else {
    showToast(t('common.login'))
    router.push('/login')
  }
}

const goToHistory = () => requireLogin('/history')
const goToFavorite = () => requireLogin('/favorite')
const goToSettings = () => router.push('/settings')

const handleLogout = () => {
  showDialog({
    title: t('common.confirm'),
    message: `${t('my.logout')}?`,
    showCancelButton: true,
  }).then((action) => {
    if (action === 'confirm') {
      userStore.logout()
      router.push('/login')
    }
  })
}

onMounted(async () => {
  try {
    await userStore.getUserInfoDetail()
  } catch (error) {
    console.error('获取用户信息失败:', error)
  }
})
</script>

<style scoped>
.my-nav {
  box-shadow: 0 1px 0 var(--divider-color);
}

/* ---------- 用户卡片 ---------- */
.profile-card {
  display: flex;
  align-items: center;
  gap: var(--space-md);
  margin: var(--space-md);
  padding: var(--space-lg);
  border-radius: var(--radius-lg);
  background: linear-gradient(135deg, var(--brand-color-light), var(--brand-color));
  color: #fff;
  box-shadow: 0 8px 20px var(--brand-color-weak);
}

.profile-card--guest {
  background: var(--bg-card);
  color: var(--text-primary);
  box-shadow: var(--shadow-card);
}

.profile-avatar {
  flex-shrink: 0;
  border: 2px solid rgba(255, 255, 255, 0.6);
}

.profile-card--guest .profile-avatar {
  border-color: var(--border-color);
}

.profile-info {
  flex: 1;
  min-width: 0;
}

.profile-name {
  font-size: 18px;
  font-weight: 700;
  margin-bottom: 4px;
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}

.profile-bio {
  font-size: var(--font-sm);
  opacity: 0.85;
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}

.profile-card--guest .profile-bio {
  color: var(--text-secondary);
  opacity: 1;
}

.profile-arrow {
  color: rgba(255, 255, 255, 0.9);
}

/* ---------- 未登录按钮 ---------- */
.guest-actions {
  display: flex;
  flex-direction: column;
  gap: 10px;
  margin: 0 var(--space-md) var(--space-md);
}

.guest-secondary {
  color: var(--text-regular);
  border-color: var(--border-color);
}

/* ---------- 菜单 ---------- */
.menu-group {
  margin: 0 var(--space-md) var(--space-md);
  border-radius: var(--radius-lg);
  overflow: hidden;
  box-shadow: var(--shadow-card);
}

.menu-group :deep(.van-cell__left-icon) {
  margin-right: 10px;
  color: var(--text-secondary);
}

.menu-group--danger :deep(.van-cell__title) {
  color: var(--brand-color);
  text-align: center;
}

.menu-group--danger :deep(.van-cell__left-icon) {
  color: var(--brand-color);
}
</style>
