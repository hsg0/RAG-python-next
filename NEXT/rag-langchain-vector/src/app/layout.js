import { Geist, Geist_Mono } from "next/font/google";
import PublicNavbar from "@/navbar/public/navbar";
import ReduxProvider from "@/components/redux/store/store";
import "./globals.css";

const geistSans = Geist({
  variable: "--font-geist-sans",
  subsets: ["latin"],
});

const geistMono = Geist_Mono({
  variable: "--font-geist-mono",
  subsets: ["latin"],
});

export const metadata = {
  title: "sunnys RAG",
  description: "Ask questions about the documents you add.",
};

export default function RootLayout({ children }) {
  return (
    <html
      lang="en"
      className={`${geistSans.variable} ${geistMono.variable} h-full antialiased`}
    >
      <body className="min-h-full flex flex-col">
        <ReduxProvider>
          <PublicNavbar />
          {children}
        </ReduxProvider>
      </body>
    </html>
  );
}
