import Header from "./components/Header";

function App() {
  return (
    <div className="min-h-screen bg-gray-50">
      <Header
        name="Лиза"
        city="Санкт-Петербург, Россия"
        mood="Радуется"
        moodReason="Аня нашла зал для выставки"
      />
    </div>
  );
}

export default App;
