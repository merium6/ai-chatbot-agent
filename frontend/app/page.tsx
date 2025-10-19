import dynamic from 'next/dynamic';

const ChatUI = dynamic(
  () => import('@/components/ChatUI').then(mod => ({ default: mod.ChatUI })),
  {
    ssr: false,
    loading: () => (
      <main className="chat-container">
        <div className="flex items-center justify-center h-screen">
          <div className="text-center">
            <div className="w-16 h-16 mx-auto mb-4 bg-blue-100 rounded-full flex items-center justify-center">
              <div className="w-8 h-8 border-4 border-blue-500 border-t-transparent rounded-full animate-spin"></div>
            </div>
            <h2 className="text-xl font-medium text-gray-900 mb-2">
              Loading RAG AI Agent
            </h2>
            <p className="text-gray-500">Please wait...</p>
          </div>
        </div>
      </main>
    ),
  }
);

export default function Home() {
  return (
    <main className="chat-container">
      <ChatUI />
    </main>
  );
}
