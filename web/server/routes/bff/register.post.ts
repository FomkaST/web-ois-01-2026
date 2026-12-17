type Credentials = { email?: string, password?: string }

export default defineEventHandler(async (event) => {
  const body = await readBody<Credentials>(event)

  const created = await callApi(event, '/api/auth/register', { method: 'POST', body })
  if (created.status !== 201) {
    setResponseStatus(event, created.status)
    return created.data
  }

  try {
    const login = await callApi(event, '/api/auth/login', {
      method: 'POST',
      body: { email: body?.email, password: body?.password },
    })
    if (login.status === 201) return login.data
  }
  catch {
  }

  setResponseStatus(event, 502)
  return {
    registered: true,
    detail: 'Аккаунт создан, но войти автоматически не удалось. Войдите с тем же email и паролем.',
  }
})
