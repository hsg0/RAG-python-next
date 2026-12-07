"use client";

// FILE: page.js
// LOCATION: NEXT/rag-langchain-vector/src/app/page.js
// WHY: Shows the home screen from the shared Redux state instead of the Next.js starter text.
// WHAT: Reads the welcome title and welcome message from the application slice and displays them.
// HOW: Uses useSelector from React Redux. Input is the application state. Output is the home screen.
// WHEN: Next.js renders this file for the / route.
// WHERE: Wrapped by ReduxProvider in src/app/layout.js. It does not call the backend.

import { useSelector } from "react-redux";

export default function Home() {
  const welcomeTitle = useSelector((state) => state.application.welcomeTitle);
  const welcomeMessage = useSelector((state) => state.application.welcomeMessage);

  return (
    <main className="flex flex-1 items-center justify-center px-6 py-16">
      <section className="w-full max-w-2xl rounded-3xl bg-white px-8 py-10 text-stone-950 shadow-sm dark:bg-stone-950 dark:text-amber-50">
        <h1 className="text-4xl font-semibold tracking-tight">{welcomeTitle}</h1>
        <p className="mt-4 text-lg leading-8 text-stone-600 dark:text-amber-100/80">{welcomeMessage}</p>
      </section>
    </main>
  );
}
