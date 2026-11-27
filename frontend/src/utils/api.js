const BASE = "https://moneymap-5zkm.onrender.com"
//const BASE = "http://127.0.0.1:8000"
export const getToken = () => localStorage.getItem("token")
export const getUser = () => JSON.parse(localStorage.getItem("user") || "null")
export const setAuth = (token, user) => {
  localStorage.setItem("token", token)
  localStorage.setItem("user", JSON.stringify(user))
}
export const clearAuth = () => {
  localStorage.removeItem("token")
  localStorage.removeItem("user")
}

export const currentMonth = () => {
  const now = new Date()
  return { month: now.getMonth() + 1, year: now.getFullYear() }
}

export const getDarkMode = () => {
  const stored = localStorage.getItem("darkMode")
  if (stored !== null) return stored === "true"
  return window.matchMedia && window.matchMedia("(prefers-color-scheme: dark)").matches
}
export const setDarkModePref = (value) => {
  localStorage.setItem("darkMode", value)
}

// App.jsx listens for these to show or hide the "server unavailable" banner.
export const SERVER_DOWN_EVENT = "moneymap:server-down"
export const SERVER_UP_EVENT = "moneymap:server-up"
const notify = (name) => window.dispatchEvent(new Event(name))

export const api = async (path, options = {}) => {
  const token = getToken()
  let res
  try {
    res = await fetch(`${BASE}${path}`, {
      ...options,
      headers: {
        "Content-Type": "application/json",
        ...(token ? { Authorization: `Bearer ${token}` } : {}),
        ...options.headers,
      },
    })
  } catch (err) {
    // Network failure, or the server is asleep/restarting and not answering.
    notify(SERVER_DOWN_EVENT)
    throw err
  }

  // 503 = the backend is up but can't reach the database right now.
  notify(res.status === 503 ? SERVER_DOWN_EVENT : SERVER_UP_EVENT)

  // Only treat 401 as "session expired" when we actually sent a token —
  // otherwise a wrong password on the login form would reload the page and
  // hide the error message.
  if (res.status === 401 && token) {
    clearAuth()
    window.location.href = "/"
  }

  const text = await res.text()
  try {
    return text ? JSON.parse(text) : {}
  } catch {
    // Non-JSON body, e.g. an HTML error page from the hosting proxy.
    return { detail: "The server sent an unexpected response — please try again." }
  }
}