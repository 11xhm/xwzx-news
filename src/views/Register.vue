<template>
  <div class="page page--no-tabbar auth-page">
    <van-nav-bar title="用户注册" left-arrow fixed @click-left="onClickLeft" />

    <div class="auth-hero">
      <div class="auth-logo">
        <van-icon name="newspaper-o" />
      </div>
      <h1 class="auth-title">创建账号</h1>
      <p class="auth-sub">加入新闻资讯，开启个性化阅读</p>
    </div>

    <van-form class="auth-form" @submit="onSubmit">
      <van-cell-group inset class="auth-fields">
        <van-field
          v-model="username"
          name="username"
          label="用户名"
          placeholder="请输入用户名"
          clearable
          :rules="[{ required: true, message: '请填写用户名' }]"
        />
        <van-field
          v-model="password"
          type="password"
          name="password"
          label="密码"
          placeholder="请输入密码"
          clearable
          :rules="[{ required: true, message: '请填写密码' }]"
        />
        <van-field
          v-model="confirmPassword"
          type="password"
          name="confirmPassword"
          label="确认密码"
          placeholder="请再次输入密码"
          clearable
          :rules="[
            { required: true, message: '请确认密码' },
            { validator: validatePassword, message: '两次密码不一致' },
          ]"
        />
      </van-cell-group>

      <div class="auth-actions">
        <van-button round block type="primary" size="large" native-type="submit">
          注册
        </van-button>
        <van-button
          round
          block
          plain
          size="large"
          class="auth-secondary"
          native-type="button"
          @click="goToLogin"
        >
          已有账号？去登录
        </van-button>
      </div>
    </van-form>
  </div>
</template>

<script setup>
import { ref } from 'vue'
import { useRouter } from 'vue-router'
import { showToast } from 'vant'
import { useUserStore } from '../store/user'

const router = useRouter()
const userStore = useUserStore()

const username = ref('')
const password = ref('')
const confirmPassword = ref('')

const validatePassword = () => password.value === confirmPassword.value

const onSubmit = async () => {
  showToast({
    type: 'loading',
    message: '注册中...',
    forbidClick: true,
    duration: 0,
  })

  try {
    const result = await userStore.register({
      username: username.value,
      password: password.value,
    })

    if (result.success) {
      showToast({ type: 'success', message: result.message })
      router.push('/')
    } else {
      showToast({ type: 'fail', message: result.message })
    }
  } catch (error) {
    showToast({ type: 'fail', message: '注册失败，请稍后再试' })
  }
}

const onClickLeft = () => router.back()
const goToLogin = () => router.push('/login')
</script>

<style scoped>
.auth-page {
  background: var(--bg-page);
}

.auth-hero {
  padding: 72px 24px 28px;
  text-align: center;
}

.auth-logo {
  width: 72px;
  height: 72px;
  margin: 0 auto 16px;
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 40px;
  color: #fff;
  border-radius: 22px;
  background: linear-gradient(135deg, var(--brand-color-light), var(--brand-color));
  box-shadow: 0 8px 20px var(--brand-color-weak);
}

.auth-title {
  margin: 0;
  font-size: 24px;
  font-weight: 700;
  color: var(--text-primary);
  letter-spacing: 1px;
}

.auth-sub {
  margin: 6px 0 0;
  font-size: var(--font-md);
  color: var(--text-secondary);
}

.auth-form {
  padding: 0 16px;
}

.auth-fields {
  border-radius: var(--radius-lg);
  overflow: hidden;
  box-shadow: var(--shadow-card);
}

.auth-actions {
  margin-top: 28px;
  display: flex;
  flex-direction: column;
  gap: 12px;
}

.auth-secondary {
  color: var(--text-regular);
  border-color: var(--border-color);
}
</style>
