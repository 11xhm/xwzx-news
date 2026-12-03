<template>
  <div class="page page--no-tabbar">
    <van-nav-bar
      title="浏览历史"
      left-text="返回"
      left-arrow
      right-text="清空"
      fixed
      @click-left="onClickLeft"
      @click-right="onClickClear"
    />

    <div v-if="list.length" class="list">
      <div
        v-for="item in list"
        :key="item.historyId ?? item.id"
        class="row-card pressable"
        @click="goToNewsDetail(item.id)"
      >
        <div class="row-card__body">
          <h4 class="row-card__title">{{ item.title }}</h4>
          <div class="row-card__meta">
            <span>{{ item.author || '佚名' }}</span>
            <span class="dot">·</span>
            <span>{{ formatTime(item.publishTime) }}</span>
          </div>
          <div v-if="item.viewTime" class="row-card__meta">浏览于 {{ item.viewTime }}</div>
        </div>

        <div v-if="item.image" class="row-card__thumb">
          <img :src="item.image" :alt="item.title" loading="lazy" />
        </div>

        <button
          class="row-del"
          aria-label="删除"
          @click.stop="confirmDelete(item.historyId ?? item.history_id ?? item.id)"
        >
          <van-icon name="cross" />
        </button>
      </div>
    </div>

    <van-empty v-else description="暂无浏览历史" />
  </div>
</template>

<script setup>
import { computed, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { showDialog } from 'vant'
import { useHistoryStore } from '../store/modules/history'
import { formatTime } from '../utils/format'

const router = useRouter()
const historyStore = useHistoryStore()

const list = computed(() => historyStore.getHistory || [])

const onClickLeft = () => router.back()
const goToNewsDetail = (id) => router.push(`/news/detail/${id}`)

const removeHistory = async (id) => {
  try {
    const result = await historyStore.removeHistoryApi(id)
    if (!result.success && !result.isLocal) {
      showDialog({ title: '提示', message: result.message || '删除失败，请稍后重试' })
    }
  } catch (error) {
    console.error('删除历史记录失败:', error)
    showDialog({ title: '提示', message: error.message || '删除失败，请稍后重试' })
  }
}

const confirmDelete = (id) => {
  showDialog({
    title: '提示',
    message: '确定要删除这条浏览记录吗？',
    showCancelButton: true,
  }).then((action) => {
    if (action === 'confirm') removeHistory(id)
  })
}

const onClickClear = async () => {
  showDialog({
    title: '提示',
    message: '确定要清空所有浏览历史吗？',
    showCancelButton: true,
  }).then(async (action) => {
    if (action === 'confirm') {
      try {
        const result = await historyStore.clearHistoryApi()
        if (!result.success && !result.isLocal) {
          showDialog({ title: '提示', message: result.message || '清空失败，请稍后重试' })
        }
      } catch (error) {
        console.error('清空历史记录失败:', error)
      }
    }
  })
}

onMounted(async () => {
  try {
    const result = await historyStore.getHistoryListApi()
    if (!result || !result.success) historyStore.loadHistory()
  } catch (error) {
    console.error('浏览历史页面：API请求异常', error)
    historyStore.loadHistory()
  }
})
</script>

<style scoped>
.list {
  padding-top: var(--space-md);
  padding-bottom: var(--space-md);
}

.dot {
  color: var(--text-placeholder);
}
</style>
