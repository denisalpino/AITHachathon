import React from 'react';
import { Link } from 'react-router-dom';
import Header from './Header';

const Home: React.FC = () => {
  return (
    <div className="home">
      <Header
        title="Добро пожаловать в ИИ-Ассистент"
        subtitle="Выберите, как вы хотите начать работу с профилем"
      />
      <div className="navigation">
        <Link to="/onboarding">
          <button>Начать опрос</button>
        </Link>
      </div>
    </div>
  );
};

export default Home;