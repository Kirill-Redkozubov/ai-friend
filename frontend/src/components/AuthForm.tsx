import { useState } from "react";
import type { SubmitEvent } from "react";
import { Eye, EyeOff, ArrowRight } from "lucide-react";
import { login, register } from "../api";
import type { User } from "../types";

type AuthFormProps = {
  onSuccess: (user: User) => void;
};

function AuthForm({ onSuccess }: AuthFormProps) {
  const [isRegister, setIsRegister] = useState(false);
  const [username, setUsername] = useState("");
  const [password, setPassword] = useState("");
  const [showPassword, setShowPassword] = useState(false);
  const [isLoading, setIsLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  async function handleSubmit(event: SubmitEvent<HTMLFormElement>) {
    event.preventDefault();

    setIsLoading(true);
    setError(null);

    try {
      const credentials = {
        username: username.trim(),
        password,
      };

      const user = isRegister
        ? await register(credentials)
        : await login(credentials);

      onSuccess(user);
    } catch (error) {
      setError(
        error instanceof Error && !(error instanceof TypeError)
          ? error.message
          : "Не удалось подключиться к серверу",
      );
    } finally {
      setIsLoading(false);
    }
  }

  function switchMode() {
    setIsRegister(!isRegister);
    setPassword("");
    setShowPassword(false);
    setError(null);
  }

  return (
    <div className="flex flex-1 items-center justify-center overflow-y-auto p-6">
      <form onSubmit={handleSubmit} className="my-auto w-full max-w-sm">
        <h2 className="text-3xl font-bold tracking-tight text-neutral-900 md:text-4xl">
          {isRegister ? "Создать аккаунт" : "Войти в чат"}
        </h2>

        <p className="mt-3 text-neutral-500">
          {isRegister
            ? "Придумайте логин и пароль, чтобы познакомиться с Лизой."
            : "Продолжите общение с Лизой."}
        </p>

        <fieldset disabled={isLoading} className="mt-8 space-y-5">
          <div>
            <label
              htmlFor="username"
              className="mb-2 block font-medium text-neutral-800"
            >
              Логин
            </label>

            <input
              id="username"
              type="text"
              autoComplete="username"
              placeholder="Введите логин"
              value={username}
              onChange={(event) => setUsername(event.target.value)}
              required
              minLength={3}
              maxLength={50}
              pattern="[a-zA-Z0-9_]+"
              title="Латинские буквы, цифры и нижнее подчёркивание"
              className="w-full rounded-2xl border border-black/15 bg-white/50 px-4 py-3.5 outline-none transition focus:border-[#802039]"
            />
          </div>

          <div>
            <label
              htmlFor="password"
              className="mb-2 block font-medium text-neutral-800"
            >
              Пароль
            </label>

            <div className="relative">
              <input
                id="password"
                type={showPassword ? "text" : "password"}
                autoComplete={isRegister ? "new-password" : "current-password"}
                placeholder="Введите пароль"
                value={password}
                onChange={(event) => setPassword(event.target.value)}
                required
                minLength={8}
                maxLength={15}
                className="w-full rounded-2xl border border-black/15 bg-white/50 px-4 py-3.5 pr-12 outline-none transition focus:border-[#802039]"
              />

              <button
                type="button"
                onClick={() => setShowPassword(!showPassword)}
                aria-label={showPassword ? "Скрыть пароль" : "Показать пароль"}
                className="absolute top-1/2 right-4 -translate-y-1/2 cursor-pointer text-neutral-500 hover:text-neutral-900"
              >
                {showPassword ? <EyeOff size={21} /> : <Eye size={21} />}
              </button>
            </div>

            {isRegister && (
              <p className="mt-2 text-sm text-neutral-500">
                От 8 до 15 символов
              </p>
            )}
          </div>

          {error && (
            <p role="alert" className="text-sm text-red-600">
              {error}
            </p>
          )}

          <button
            type="submit"
            className="flex w-full cursor-pointer items-center justify-center gap-2 rounded-2xl bg-[#802039] py-3.5 font-medium text-white transition-colors hover:bg-[#68192e] disabled:cursor-not-allowed disabled:opacity-50"
          >
            {isLoading
              ? "Загрузка..."
              : isRegister
                ? "Создать аккаунт"
                : "Войти"}

            {!isLoading && <ArrowRight size={20} />}
          </button>

          <p className="text-center text-sm text-neutral-500">
            {isRegister ? "Уже есть аккаунт?" : "Нет аккаунта?"}{" "}
            <button
              type="button"
              onClick={switchMode}
              className="cursor-pointer font-medium text-[#802039] hover:underline"
            >
              {isRegister ? "Войти" : "Зарегистрироваться"}
            </button>
          </p>
        </fieldset>
      </form>
    </div>
  );
}

export default AuthForm;
