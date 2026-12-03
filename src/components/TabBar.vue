<template>
  <van-tabbar v-model="active" route class="app-tabbar">
    <van-tabbar-item to="/home" icon="home-o">{{ $t('nav.home') }}</van-tabbar-item>
    <van-tabbar-item to="/aichat" icon="chat-o">{{ $t('nav.aiChat') }}</van-tabbar-item>
    <van-tabbar-item to="/my" icon="user-o">{{ $t('nav.my') }}</van-tabbar-item>
  </van-tabbar>
</template>

<script setup>
import { ref } from 'vue'
import { useRoute } from 'vue-router'

const route = useRoute()
const active = ref(0)

// 根据当前路由路径设置激活的标签
const setActiveTab = () => {
  const path = route.path
  if (path.includes('/home')) {
    active.value = 0
  } else if (path.includes('/aichat')) {
    active.value = 1
  } else if (path.includes('/my')) {
    active.value = 2
  }
}

// 初始化时设置激活标签
setActiveTab()
</script>

<style scoped>
/* 顶部一条极细分隔线 + 轻微投影，让标签栏从内容区「浮起来」 */
.app-tabbar {
  box-shadow: 0 -1px 0 var(--divider-color), 0 -6px 16px rgba(0, 0, 0, 0.03);
}

.app-tabbar :deep(.van-tabbar-item__icon) {
  font-size: 21px;
  margin-bottom: 2px;
}

.app-tabbar :deep(.van-tabbar-item__text) {
  font-size: 11px;
  line-height: 1.2;
}

/* 激活项图标轻微放大，强化当前所在的页面 */
.app-tabbar :deep(.van-tabbar-item--active .van-tabbar-item__icon) {
  transform: translateY(-1px);
  transition: transform 0.2s ease;
}
</style>
