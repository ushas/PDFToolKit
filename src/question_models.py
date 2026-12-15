from abc import ABC, abstractmethod

class BaseQuestion(ABC):
    """Abstract base class representing a general question entity."""

    def __init__(
            self,
            subject_name: str,
            chapter_name: str,
            question_text: str,
            correct_answer: str = "",
            source_pdf: str = ""
    ):
        self.subject_name = subject_name.strip()
        self.chapter_name = chapter_name.strip()
        self.question_text = question_text.strip()
        self.correct_answer = correct_answer.strip()
        self.source_pdf = source_pdf.strip()

    @abstractmethod
    def get_question_type(self) -> str:
        """Returns the specific question type identifier."""
        pass

    @abstractmethod
    def format_options(self) -> str:
        """Returns formatted answer options string for database storage."""
        pass

    def to_db_tuple(self) -> tuple[str, str, str, str, str, str, str]:
        """Polymorphic serializer returning a tuple matching the MySQL table columns."""
        return (
            self.subject_name,
            self.chapter_name,
            self.get_question_type(),
            self.question_text,
            self.format_options(),
            self.correct_answer,
            self.source_pdf
        )

class SubjectiveQuestion(BaseQuestion):
    """Subclass for open-ended / long-answer subjective questions."""

    def __init__(
            self,
            subject_name: str,
            chapter_name: str,
            question_text: str,
            model_answer: str = "",
            source_pdf: str = ""
    ):
        super().__init__(subject_name, chapter_name, question_text, model_answer, source_pdf)

    def get_question_type(self) -> str:
        return "SUBJECTIVE"

    def format_options(self) -> str:
        return ""

class ObjectiveQuestion(BaseQuestion):
    """Intermediate subclass for objective questions with selectable options."""

    def __init__(
            self,
            subject_name: str,
            chapter_name: str,
            question_text: str,
            options: list[str],
            correct_answer: str = "",
            source_pdf: str = ""
    ):
        super().__init__(subject_name, chapter_name, question_text, correct_answer, source_pdf)
        self.options = [opt.strip() for opt in options if opt.strip()]

    def format_options(self) -> str:
        return " | ".join(self.options)

class TrueFalseQuestion(ObjectiveQuestion):
    """Subclass for binary True / False objective questions."""

    def __init__(
            self,
            subject_name: str,
            chapter_name: str,
            question_text: str,
            options: list[str] | None = None,
            correct_answer: str = "",
            source_pdf: str = ""
    ):
        tf_opts = options if options else ["True", "False"]
        super().__init__(subject_name, chapter_name, question_text, tf_opts, correct_answer, source_pdf)

    def get_question_type(self) -> str:
        return "TRUE_FALSE"

class MultipleChoiceQuestion(ObjectiveQuestion):
    """Subclass for multiple-choice objective questions (A/B/C/D or plain choice lists)."""

    def get_question_type(self) -> str:
        return "MULTIPLE_CHOICE"

class QuestionStoreInterface(ABC):
    """Interface defining the contract for storing any BaseQuestion subclass."""

    @abstractmethod
    def save(self, question: BaseQuestion) -> tuple[bool, str]:
        """Stores a single Question object."""
        pass

    @abstractmethod
    def save_batch(self, questions: list[BaseQuestion]) -> tuple[bool, str]:
        """Stores a list of Question objects."""
        pass
