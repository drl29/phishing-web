import catalogue from '@data/catalogue.json';
import quiz from '@data/quiz.json';

export const signals = catalogue.signals;

export function getSignal(id) {
  return signals.find((signal) => signal.id === id);
}

export const quizEmails = [...quiz.emails].sort((a, b) => a.quiz_order - b.quiz_order);

export function annotationsOf(emailId) {
  return quiz.annotations.filter((annotation) => annotation.email_id === emailId);
}
