import { Component, ReactNode } from 'react';

interface State {
  hasError: boolean;
}

export class ErrorBoundary extends Component<{ children: ReactNode }, State> {
  state: State = { hasError: false };

  static getDerivedStateFromError() {
    return { hasError: true };
  }

  render() {
    if (this.state.hasError) {
      return (
        <div className="m-6 rounded border border-red-200 bg-red-50 p-4 text-sm text-red-800">
          The interface failed to render this view. Refresh and try again.
        </div>
      );
    }
    return this.props.children;
  }
}
